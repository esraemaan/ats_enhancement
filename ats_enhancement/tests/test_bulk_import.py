import io
from types import SimpleNamespace
from unittest.mock import patch
import frappe
from frappe.tests.utils import FrappeTestCase
from ats_enhancement.api import bulk_import_resumes
from ats_enhancement.tests.test_resume_parser import _build_minimal_pdf

class _FakeFileStorage:
    def __init__(self, items):
        self._items = items

    def getlist(self, key):
        return self._items if key == "file" else []

class TestBulkImportResumes(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def test_bulk_import_rejects_missing_or_non_pdf_file(self):
        with patch.object(frappe, "request", SimpleNamespace(files=_FakeFileStorage([]))):
            self.assertRaises(frappe.ValidationError, bulk_import_resumes)

        bad_file = SimpleNamespace(filename="notes.txt", stream=io.BytesIO(b"hello"))
        with patch.object(frappe, "request", SimpleNamespace(files=_FakeFileStorage([bad_file]))):
            self.assertRaises(frappe.ValidationError, bulk_import_resumes)

    @patch("ats_enhancement.utils.parse_resume.generate_summary", return_value="AI summary unavailable")
    @patch("frappe.enqueue")
    def test_bulk_import_creates_three_applicants_and_populates_scores(self, _mock_enqueue, _mock_summary):
        uploads = [
            SimpleNamespace(
                filename="alice_python.pdf",
                stream=io.BytesIO(_build_minimal_pdf("Alice Python SQL 5 years experience")),
            ),
            SimpleNamespace(
                filename="bob_react.pdf",
                stream=io.BytesIO(_build_minimal_pdf("Bob React Node.js 3 years experience")),
            ),
            SimpleNamespace(
                filename="charlie_docker.pdf",
                stream=io.BytesIO(_build_minimal_pdf("Charlie Docker AWS Git 4 years experience")),
            ),
        ]

        with patch.object(frappe, "request", SimpleNamespace(files=_FakeFileStorage(uploads))):
            result = bulk_import_resumes()

        self.assertEqual(result["created"], 3)
        self.assertEqual(len(result["names"]), 3)

        for applicant_name in result["names"]:
            doc = frappe.get_doc("Job Applicant", applicant_name)
            self.assertEqual(doc.status, "Open")
            self.assertTrue(doc.resume_attachment.startswith("/private/files/"))
            self.assertGreater(doc.ai_score, 0.0)
            self.assertTrue(bool(doc.ai_summary))
