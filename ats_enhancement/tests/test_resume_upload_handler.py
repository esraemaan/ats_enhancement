import os
import tempfile
from unittest.mock import patch
import frappe
from frappe.tests.utils import FrappeTestCase
from ats_enhancement.job_applicant.job_applicant import process_applicant_resume

class TestResumeUploadHandler(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    @patch("frappe.enqueue")
    def test_on_update_enqueues_when_resume_attached(self, mock_enqueue):
        applicant = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Enqueue Happy Candidate",
            "email_id": "enqueue.happy@example.com",
            "resume_attachment": "/files/sample_resume.pdf",
        }).insert(ignore_permissions=True)

        mock_enqueue.assert_called_once_with(
            "ats_enhancement.job_applicant.job_applicant.process_applicant_resume",
            queue="short",
            job_applicant=applicant.name,
            enqueue_after_commit=True,
        )

    @patch("frappe.enqueue")
    def test_on_update_skips_enqueue_when_no_resume_or_already_scored(self, mock_enqueue):
        applicant = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "No Resume Candidate",
            "email_id": "no.resume@example.com",
        }).insert(ignore_permissions=True)
        mock_enqueue.assert_not_called()

        applicant.resume_attachment = "/files/sample_resume.pdf"
        applicant.ai_score = 85.0
        applicant.save(ignore_permissions=True)
        mock_enqueue.assert_not_called()

    @patch("ats_enhancement.job_applicant.job_applicant.generate_summary", return_value="Strong Python & Frappe developer.")
    def test_process_applicant_resume_populates_fields(self, _mock_summary):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
            tmp.write(b"Senior engineer skilled in Python, SQL, Frappe, and Git with 3 years experience.")
            tmp_path = tmp.name

        try:
            applicant = frappe.get_doc({
                "doctype": "Job Applicant",
                "applicant_name": "Worker Test Candidate",
                "email_id": "worker.test@example.com",
                "resume_attachment": tmp_path,
            }).insert(ignore_permissions=True)

            result = process_applicant_resume(applicant.name)
            self.assertIsNotNone(result)

            reloaded = frappe.get_doc("Job Applicant", applicant.name)
            self.assertEqual(reloaded.ai_score, 100.0)
            self.assertEqual(reloaded.ai_summary, "Strong Python & Frappe developer.")
            extracted_names = [row.skill_name for row in reloaded.skills_extracted]
            self.assertEqual(extracted_names, ["frappe", "git", "python", "sql"])
        finally:
            os.remove(tmp_path)
