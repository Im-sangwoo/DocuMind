import io
import unittest
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfWriter
from test_search import client, pdf_bytes


class RecognitionTests(unittest.TestCase):
    def sample(self, fmt):
        image = Image.new("RGB", (1400, 400), "white")
        font = Path("C:/Windows/Fonts/malgun.ttf")
        text = "Library books 14"
        if font.exists():
            text = "도서 대출 기간은 14일입니다.\nLibrary books"
        face = ImageFont.truetype(str(font), 62) if font.exists() else ImageFont.load_default(size=62)
        ImageDraw.Draw(image).multiline_text((45, 60), text, font=face, fill="black", spacing=20)
        buf = io.BytesIO()
        image.save(buf, fmt, resolution=160)
        return buf.getvalue()

    def test_mixed_pdf(self):
        writer = PdfWriter()
        writer.append(io.BytesIO(pdf_bytes()))
        writer.append(io.BytesIO(self.sample("PDF")))
        buf = io.BytesIO()
        writer.write(buf)
        res = client.post("/api/pdf", files={"file": ("mixed.pdf", buf.getvalue())})
        self.assertEqual(res.status_code, 200, res.text)
        self.assertEqual(res.json()["ocr_pages"], [3])
        data = client.post("/api/search", json={"key": res.json()["key"], "question": "도서 대출 기간 14일"})
        hits = data.json()["hits"]
        page = next(hit for hit in hits if hit["page"] == 3)
        self.assertIn("14", page["text"])
        self.assertIn("Library", page["text"])
        if Path("C:/Windows/Fonts/malgun.ttf").exists():
            self.assertIn("대출", page["text"])

    def test_images(self):
        for fmt in ["PNG", "JPEG"]:
            with self.subTest(fmt=fmt):
                res = client.post("/api/document", files={"file": ("scan."+fmt, self.sample(fmt))})
                self.assertEqual(res.status_code, 200, res.text)
                self.assertEqual(res.json()["ocr_pages"], [1])

    def test_blank(self):
        buf = io.BytesIO()
        Image.new("RGB", (400, 400), "white").save(buf, "PNG")
        res = client.post("/api/document", files={"file": ("blank.png", buf.getvalue())})
        self.assertEqual(res.status_code, 422)
