"""스크립트의 결정적인 부분을 확인한다 (Chrome·Codex 없이 돈다).

    python3 -m unittest discover -s tests -v
"""
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import compose  # noqa: E402
import gen_element  # noqa: E402
import rfp_text  # noqa: E402

HP = "http://www.hancom.co.kr/hwpml/2011/paragraph"
SECTION = f"""<?xml version="1.0" encoding="UTF-8"?>
<hs:sec xmlns:hs="http://www.hancom.co.kr/hwpml/2011/section" xmlns:hp="{HP}">
  <hp:p><hp:run><hp:t>사 업 명 : 예시 포털 고도화 사업</hp:t></hp:run></hp:p>
  <hp:p><hp:run><hp:tbl><hp:tr><hp:tc><hp:subList>
    <hp:p><hp:run><hp:t>주관기관</hp:t></hp:run></hp:p>
  </hp:subList></hp:tc></hp:tr></hp:tbl></hp:run></hp:p>
</hs:sec>"""


def chunks(png):
    out, pos = [], 8
    while pos < len(png):
        length = struct.unpack(">I", png[pos:pos + 4])[0]
        out.append((png[pos + 4:pos + 8], png[pos + 8:pos + 8 + length]))
        pos += 12 + length
    return out


def tiny_png():
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(b"\x00\xff\xff\xff")) + chunk(b"IEND", b"")


class RfpTextTest(unittest.TestCase):
    def test_reads_hwpx_paragraphs_once_including_table_cells(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rfp.hwpx"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("Contents/section0.xml", SECTION)
                z.writestr("Preview/PrvText.txt", "제 안 요 청 서")
            text = rfp_text.hwpx_text(path)
        self.assertIn("제 안 요 청 서", text)
        self.assertEqual(text.count("예시 포털 고도화 사업"), 1)
        self.assertEqual(text.count("주관기관"), 1)


class PngDpiTest(unittest.TestCase):
    def test_sets_300dpi_once_and_keeps_chunk_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.png"
            path.write_bytes(tiny_png())
            compose.set_png_dpi(path)
            compose.set_png_dpi(path)
            kinds = [k for k, _ in chunks(path.read_bytes())]
            phys = dict(chunks(path.read_bytes()))[b"pHYs"]
        self.assertEqual(kinds, [b"IHDR", b"pHYs", b"IDAT", b"IEND"])
        self.assertEqual(struct.unpack(">IIB", phys), (11811, 11811, 1))


class PromptTest(unittest.TestCase):
    def test_fills_preset_fields_and_joins_lists(self):
        prompt = gen_element.build_prompt({"preset": "3d-illustration", "fields": {
            "center": "a glass shield", "landmark": "a campus", "cards": ["login", "fingerprint"], "tone": "white + blue"}})
        self.assertIn("a glass shield", prompt)
        self.assertIn("login, fingerprint", prompt)
        self.assertNotIn("{", prompt)

    def test_stops_when_a_preset_field_is_missing(self):
        with self.assertRaises(SystemExit):
            gen_element.build_prompt({"preset": "3d-illustration", "fields": {"center": "x"}})


class NextPathTest(unittest.TestCase):
    def test_does_not_reuse_the_name_of_an_image_that_is_still_there(self):
        with tempfile.TemporaryDirectory() as tmp:
            elements = Path(tmp)
            for name in ("A-2.png", "A-3.png", "B-9.png"):
                (elements / name).touch()
            self.assertEqual(gen_element.next_path(elements, "A").name, "A-4.png")
            self.assertEqual(gen_element.next_path(elements, "C").name, "C-1.png")


if __name__ == "__main__":
    unittest.main()
