import pytest

from contractKit import extract_text_from_pdf
from contractKit.errors import PdfReadError


def _make_pdf(*page_texts: str) -> bytes:
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
    ]

    content = (
        f"BT /F1 12 Tf 72 720 Td ({page_texts[0]}) Tj ET".encode("latin-1")
        if page_texts
        else b""
    )
    stream = (
        b"<< /Length "
        + str(len(content)).encode()
        + b" >>\nstream\n"
        + content
        + b"\nendstream"
    )
    objects.append(stream)
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += f"{index} 0 obj\n".encode()
        pdf += obj + b"\nendobj\n"

    xref_pos = len(pdf)
    pdf += b"xref\n0 " + str(len(objects) + 1).encode() + b"\n"
    pdf += b"0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n".encode()

    pdf += (
        b"trailer\n<< /Size "
        + str(len(objects) + 1).encode()
        + b" /Root 1 0 R >>\nstartxref\n"
        + str(xref_pos).encode()
        + b"\n%%EOF\n"
    )
    return bytes(pdf)


def test_extracts_text_from_pdf(tmp_path):
    pdf = tmp_path / "sample.pdf"
    pdf.write_bytes(_make_pdf("SAMPLE CLAUSE ONE"))

    text = extract_text_from_pdf(str(pdf))

    assert "SAMPLE CLAUSE ONE" in text


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        extract_text_from_pdf("/no/such/file.pdf")


def test_scanned_pdf_without_ocr_gives_clear_error(tmp_path):
    pdf = tmp_path / "scan.pdf"
    pdf.write_bytes(_make_pdf())

    with pytest.raises(PdfReadError, match="contractkit\\[ocr\\]"):
        extract_text_from_pdf(str(pdf))


def test_use_ocr_disabled_returns_empty_string(tmp_path):
    pdf = tmp_path / "scan.pdf"
    pdf.write_bytes(_make_pdf())

    assert extract_text_from_pdf(str(pdf), use_ocr=False) == ""
