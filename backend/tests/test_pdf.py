from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfWriter

from app.main import app
from app.pdf import PdfExtractionError, extract_text

client = TestClient(app)


def test_pdf_without_text_is_rejected():
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buffer = BytesIO()
    writer.write(buffer)

    with pytest.raises(PdfExtractionError):
        extract_text(buffer.getvalue())


def test_corrupt_pdf_is_rejected():
    with pytest.raises(PdfExtractionError):
        extract_text(b"%PDF-1.4 esto no es un pdf")


def test_upload_rejects_non_pdf():
    response = client.post(
        "/documents/upload",
        files={"file": ("notas.txt", b"hola, esto no es un pdf", "text/plain")},
    )

    assert response.status_code == 415