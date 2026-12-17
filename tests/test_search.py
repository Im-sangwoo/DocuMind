import io
import unittest
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.generic import NameObject, DecodedStreamObject, DictionaryObject
from app import app

client = TestClient(app)


def pdf_bytes():
    writer = PdfWriter()
    for sentence in ("The kitchen is open from noon until five.", "The library loans books for fourteen days."):
        page = writer.add_blank_page(400, 400)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        stream = DecodedStreamObject()
        stream.set_data(f"BT /F1 12 Tf 20 200 Td ({sentence}) Tj ET".encode())
        page.replace_contents(stream)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


class TestSearch(unittest.TestCase):
    def test_demo(self):
        key = client.post("/api/demo").json()["key"]
        for question, page in [("책을 며칠 동안 빌릴 수 있나요?", 2), ("회의실은 어떻게 예약해요?", 3),
                               ("자료실 운영 시간은?", 1)]:
            data = client.post("/api/search", json=dict(key=key, question=question)).json()
            print(question, data["hits"][0]["page"], data["ms"], "ms")
            self.assertEqual(data["hits"][0]["page"], page)
            self.assertIsNone(data["answer"])

    def test_pdf(self):
        r = client.post("/api/pdf", files={"file": ("test.pdf", pdf_bytes())})
        self.assertEqual(r.json()["pages"], 2)
        key = r.json()["key"]
        query = dict(key=key, question="How long can I borrow books?")
        self.assertEqual(client.post("/api/search", json=query).json()["hits"][0]["page"], 2)
        client.delete("/api/document/"+key)
        self.assertEqual(client.post("/api/search", json=query).status_code, 404)

    def test_invalid(self):
        self.assertEqual(client.post("/api/pdf", files={"file": ("bad.pdf", b"bad")}).status_code, 422)
        self.assertEqual(client.get("/").status_code, 200)
