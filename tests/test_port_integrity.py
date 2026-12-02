"""Offline integrity checks for this Vita port's tracked package metadata."""
from pathlib import Path
import struct
import zlib
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SCE_SYS = ROOT / "sce_sys"
EXPECTED_TITLE_ID = "RENPYHIKE"


def read_sfo(path: Path) -> dict[str, str]:
    raw = path.read_bytes()
    if len(raw) < 20 or raw[:4] != b"\x00PSF":
        raise ValueError("not a valid SFO header")
    key_offset, data_offset, count = struct.unpack_from("<III", raw, 8)
    index_end = 20 + count * 16
    if (
        count == 0
        or count > 256
        or index_end > len(raw)
        or key_offset < index_end
        or key_offset > data_offset
        or data_offset > len(raw)
    ):
        raise ValueError("invalid SFO index table")
    values: dict[str, str] = {}
    for index in range(count):
        entry = 20 + index * 16
        key_rel, fmt, length, max_length, data_rel = struct.unpack_from("<HHIII", raw, entry)
        key_pos, data_pos = key_offset + key_rel, data_offset + data_rel
        if (
            key_pos < key_offset
            or key_pos >= data_offset
            or data_pos < data_offset
            or data_pos + length > len(raw)
            or length > max_length
        ):
            raise ValueError("SFO entry is outside file bounds")
        key_end = raw.find(bytes((0,)), key_pos, data_offset)
        if key_end < 0:
            raise ValueError("unterminated SFO key")
        key = raw[key_pos:key_end].decode("utf-8")
        if key in values:
            raise ValueError("duplicate SFO key: " + key)
        payload = raw[data_pos:data_pos + length].split(bytes((0,)), 1)[0]
        values[key] = payload.decode("utf-8") if fmt == 0x0204 else payload.hex()
    return values


class VitaPortIntegrityTests(unittest.TestCase):
    def test_sfo_identity(self):
        metadata = read_sfo(SCE_SYS / "param.sfo")
        self.assertEqual(metadata.get("TITLE_ID"), EXPECTED_TITLE_ID)
        self.assertEqual(metadata.get("CATEGORY"), "gd")
        self.assertTrue(metadata.get("TITLE", "").strip())
        self.assertTrue(metadata.get("APP_VER", "").strip())

    def test_livearea_assets(self):
        for relative in ("icon0.png", "pic0.png", "livearea/contents/bg.png", "livearea/contents/startup.png"):
            self.assertTrue((SCE_SYS / relative).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), relative)
        ET.parse(SCE_SYS / "livearea/contents/template.xml")

    def test_original_game_payload_is_not_redistributed(self):
        self.assertFalse((ROOT / "game").exists())




    def test_livearea_references_are_confined_to_contents(self):
        contents = SCE_SYS / "livearea" / "contents"
        root = ET.parse(contents / "template.xml").getroot()
        for tag in ("image", "startup-image"):
            nodes = [node for node in root.iter() if node.tag.rsplit("}", 1)[-1] == tag]
            self.assertEqual(len(nodes), 1, tag)
            filename = (nodes[0].text or "").strip()
            self.assertTrue(filename, tag)
            self.assertEqual(Path(filename).name, filename, tag)
            self.assertNotIn("/", filename, tag)
            self.assertNotIn("\\", filename, tag)
            self.assertTrue((contents / filename).is_file(), filename)

    def test_livearea_png_headers_have_valid_crc_and_fields(self):
        relative_files = (
            "icon0.png",
            "pic0.png",
            "livearea/contents/bg.png",
            "livearea/contents/startup.png",
        )
        valid_depths = {
            0: {1, 2, 4, 8, 16},
            2: {8, 16},
            3: {1, 2, 4, 8},
            4: {8, 16},
            6: {8, 16},
        }
        for relative in relative_files:
            data = (SCE_SYS / relative).read_bytes()
            self.assertGreaterEqual(len(data), 33, relative)
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n", relative)
            self.assertEqual(data[12:16], b"IHDR", relative)
            self.assertEqual(struct.unpack(">I", data[8:12])[0], 13, relative)
            self.assertEqual(zlib.crc32(data[12:29]) & 0xFFFFFFFF, struct.unpack(">I", data[29:33])[0], relative)
            width, height = struct.unpack(">II", data[16:24])
            bit_depth, color_type, compression, filter_method, interlace = data[24:29]
            self.assertGreater(width, 0, relative)
            self.assertGreater(height, 0, relative)
            self.assertLessEqual(width, 0x7FFFFFFF, relative)
            self.assertLessEqual(height, 0x7FFFFFFF, relative)
            self.assertIn(color_type, valid_depths, relative)
            self.assertIn(bit_depth, valid_depths[color_type], relative)
            self.assertEqual(compression, 0, relative)
            self.assertEqual(filter_method, 0, relative)
            self.assertIn(interlace, (0, 1), relative)


def build_sfo(entries):
    keys = [key.encode("ascii") + bytes((0,)) for key, _value in entries]
    values = [value.encode("ascii") + bytes((0,)) for _key, value in entries]
    key_offset = 20 + 16 * len(entries)
    data_offset = key_offset + sum(len(key) for key in keys)
    index = []
    key_cursor = 0
    data_cursor = 0
    for key, value in zip(keys, values):
        index.append(struct.pack("<HHIII", key_cursor, 0x0204, len(value), len(value), data_cursor))
        key_cursor += len(key)
        data_cursor += len(value)
    return (
        bytes((0,)) + b"PSF"
        + struct.pack("<IIII", 0x00000101, key_offset, data_offset, len(entries))
        + b"".join(index)
        + b"".join(keys)
        + b"".join(values)
    )


class SfoReaderHardeningTests(unittest.TestCase):
    def test_sfo_reader_rejects_duplicate_metadata_keys(self):
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.sfo"
            path.write_bytes(build_sfo([("TITLE_ID", EXPECTED_TITLE_ID), ("TITLE_ID", EXPECTED_TITLE_ID)]))
            with self.assertRaisesRegex(ValueError, "duplicate SFO key"):
                read_sfo(path)

    def test_sfo_reader_rejects_key_terminators_outside_the_key_table(self):
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            raw = bytearray(build_sfo([("TITLE_ID", EXPECTED_TITLE_ID)]))
            data_offset = struct.unpack_from("<I", raw, 12)[0]
            raw[data_offset - 1] = ord("X")
            path = Path(directory) / "unterminated-key.sfo"
            path.write_bytes(raw)
            with self.assertRaisesRegex(ValueError, "unterminated SFO key"):
                read_sfo(path)

if __name__ == "__main__":
    unittest.main()
