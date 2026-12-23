import os
import tempfile
import unittest
from ats_enhancement.utils.resume_parser import extract_text_from_resume

def _build_minimal_pdf(text: str) -> bytes:
    """Build a valid single-page PDF containing the given ASCII text without external dependencies."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET".encode("ascii")
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        f"4 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]
    header = b"%PDF-1.4\n"
    offsets = []
    body = bytearray()
    pos = len(header)
    for obj in objects:
        offsets.append(pos)
        body.extend(obj)
        pos += len(obj)

    xref_pos = pos
    xref = [f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii")]
    for off in offsets:
        xref.append(f"{off:010d} 00000 n \n".encode("ascii"))

    trailer = f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    return header + bytes(body) + b"".join(xref) + trailer

class TestResumeParserPDF(unittest.TestCase):
    def test_extract_text_from_valid_pdf(self):
        pdf_bytes = _build_minimal_pdf("Hajira Anjum - Python and Frappe Developer")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(pdf_bytes)
            tmp_path = tmp.name

        try:
            extracted = extract_text_from_resume(tmp_path)
            self.assertIn("Hajira Anjum - Python and Frappe Developer", extracted)
        finally:
            os.remove(tmp_path)

    def test_extract_text_edge_cases(self):
        self.assertEqual(extract_text_from_resume(""), "")
        self.assertEqual(extract_text_from_resume(None), "")
        self.assertEqual(extract_text_from_resume("/files/does_not_exist_123.pdf"), "")

    def test_extract_text_non_pdf_fallback(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(b"Plain text resume fallback content")
            tmp_path = tmp.name

        try:
            self.assertEqual(extract_text_from_resume(tmp_path), "Plain text resume fallback content")
        finally:
            os.remove(tmp_path)
