"""CPU-only rendering for document search. Caller serializes PDFium access."""
from contextlib import contextmanager
import pypdfium2 as pdfium


@contextmanager
def render_page(document, number):
    page = document[number]
    try:
        width, height = page.get_size()
        if min(width, height) <= 0:
            raise ValueError("Invalid page dimensions")
        scale = min(3.5, 2800 / max(width, height))
        bitmap = page.render(scale=scale, grayscale=True)
        try:
            with bitmap.to_pil() as image:
                yield image
        finally:
            bitmap.close()
    finally:
        page.close()
