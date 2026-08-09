from __future__ import annotations

import os

from .errors import PdfReadError


def extract_text_from_pdf(pdf_path: str, use_ocr: bool = True) -> str:
    """Extract text from a PDF file.

    Text is extracted with ``pypdf`` first. If the document is a scan with no
    extractable text, an OCR pass is attempted (requires ``contractkit[ocr]``).
    """
    if not pdf_path or not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    text = _extract_pypdf(pdf_path)

    if text.strip():
        return text

    if not use_ocr:
        return ""

    return _extract_ocr(pdf_path)


def _extract_pypdf(pdf_path: str) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise PdfReadError(
            "pypdf is required for PDF reading. Install with `pip install contractkit`."
        ) from exc

    try:
        reader = PdfReader(pdf_path)
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    except Exception as exc:
        raise PdfReadError(f"Failed to read PDF: {exc}") from exc


def _extract_ocr(pdf_path: str) -> str:
    try:
        import pypdfium2 as pdfium
        import pytesseract
    except ImportError as exc:
        raise PdfReadError(
            "PDF has no extractable text and OCR is not installed. "
            "Install with `pip install contractkit[ocr]`."
        ) from exc

    try:
        pages = []
        pdf = pdfium.PdfDocument(pdf_path)
        for page in pdf:
            image = page.render(scale=2.0).to_pil()
            pages.append(pytesseract.image_to_string(image))
        pdf.close()
        return "\n".join(pages).strip()
    except Exception as exc:
        raise PdfReadError(f"OCR failed: {exc}") from exc
