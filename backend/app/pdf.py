from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError


class PdfExtractionError(Exception):
    pass


def extract_text(data: bytes) -> str:
    try: 
        reader = PdfReader(BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages]

    except PdfReadError as exc:
        raise PdfExtractionError("No se pudo leer el PDF.") from exc

    text = "\n\n".join(page.strip() for page in pages if page.strip())

    if not text:
        raise PdfExtractionError("El PDF no contiene texto seleccionable (¿es un escaneo?).")

    return text