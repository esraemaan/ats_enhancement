import io
from types import SimpleNamespace
from unittest.mock import patch
import frappe
from frappe.tests.utils import FrappeTestCase
from ats_enhancement.api import bulk_import_resumes
from ats_enhancement.tests.test_resume_parser import _build_minimal_pdf

class TestBulkImportResumes(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def test_bulk_import_rejects_missing_or_non_pdf_file(self):
        with patch.object(frappe, "request", SimpleNamespace(files={})):
            self.assertRaises(frappe.ValidationError, bulk_import_resumes)

        bad_file = SimpleNamespace(filename="notes.txt", stream=io.BytesIO(b"hello"))
        with patch.object(frappe, "request", SimpleNamespace(files={"file": bad_file})):
            self.assertRaises(frappe.ValidationError, bulk_import_resumes)

    @patch("frappe.enqueue")
    def test_bulk_import_creates_applicant_and_attaches_pdf(self, mock_enqueue):
        pdf_bytes = _build_minimal_pdf("Jane Doe - Python Developer")
        upload = SimpleNamespace(filename="jane_doe_resume.pdf", stream=io.BytesIO(pdf_bytes))

        with patch.object(frappe, "request", SimpleNamespace(files={"file": upload})):
            result = bulk_import_resumes()

        self.assertEqual(result["applicant_name"], "Jane Doe Resume")
        self.assertTrue(frappe.db.exists("Job Applicant", result["job_applicant"]))
        self.assertIn("jane_doe_resume", result["file_url"])
        self.assertTrue(result["file_url"].endswith(".pdf"))
        mock_enqueue.assert_called_once()
