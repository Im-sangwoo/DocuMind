"""CPU-only rendering for document search. Caller serializes PDFium access."""
from contextlib import contextmanager
import pypdfium2 as pdfium
from PIL import Image, JpegImagePlugin, PngImagePlugin


@contextmanager
def render_page(document, number):
    page = document[number]
    try:
        width, height = page.get_size()
        if min(width, height) <= 0:
            raise ValueError("Invalid page dimensions")
        scale = min(3.5, 2800 / max(width, height))
        # Avoid resampling a full-page scan above its source resolution.
        image = next(page.get_objects(filter=[pdfium.raw.FPDF_PAGEOBJ_IMAGE]), None)
        if image is not None:
            left, bottom, right, top = image.get_pos()
            if (right-left)*(top-bottom) >= width*height*0.95:
                native = max(image.get_size()) / max(width, height)
                scale = min(scale, max(1.5, native))
        bitmap = page.render(scale=scale, grayscale=True)
        try:
            with bitmap.to_pil() as image:
                yield image
        finally:
            bitmap.close()
    finally:
        page.close()


from pathlib import Path
import tesserocr


def reader():
    return tesserocr.PyTessBaseAPI(
        path=str(Path(__file__).resolve().parent / "models"),
        lang="kor+eng", psm=tesserocr.PSM.SPARSE_TEXT,
    )


def recognize(engine, image):
    engine.SetImage(image)
    try:
        return engine.GetUTF8Text().strip()
    finally:
        engine.Clear()


def read_pages(pdf, data):
    from contextlib import ExitStack
    pages, scanned = [], []
    with ExitStack() as stack:
        document = engine = None
        for n, page in enumerate(pdf.pages):
            try:
                text = page.extract_text() or ""
            except Exception:
                text = ""
            if not any(c.isalnum() for c in text):
                if document is None:
                    document = pdfium.PdfDocument(data)
                    stack.callback(document.close)
                    engine = stack.enter_context(reader())
                with render_page(document, n) as image:
                    text = recognize(engine, image)
                scanned.append(n + 1)
            pages.append(text)
    return pages, scanned

def read_image(data):
    from io import BytesIO
    from PIL import ImageOps
    with Image.open(BytesIO(data), formats=["JPEG", "PNG"]) as original:
        if original.width * original.height > 16_000_000:
            raise ValueError("Image exceeds 16 MP")
        original.thumbnail((3200, 3200))
        with ImageOps.exif_transpose(original) as image:
            if image.mode in ("RGBA", "LA", "P"):
                rgba = image.convert("RGBA")
                image = Image.new("RGB", rgba.size, "white")
                image.paste(rgba, mask=rgba.getchannel("A"))
            with reader() as engine:
                return recognize(engine, image.convert("L"))
