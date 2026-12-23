import os
import tempfile
from unittest.mock import MagicMock, patch
import frappe
from frappe.tests.utils import FrappeTestCase
from ats_enhancement.utils.ai_summary import generate_summary
from ats_enhancement.utils.parse_resume import parse_resume

class TestAISummaryGroq(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    @patch("requests.post")
    def test_generate_summary_happy_path(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "choices": [
                {
                    "message": {
                        "content": (
                            "Experienced Python and Frappe developer with 4 years of backend engineering experience. "
                            "Skilled in SQL, REST APIs, and scalable ERP workflows. "
                            "Demonstrated strong delivery across enterprise HR automation projects."
                        )
                    }
                }
            ]
        }
        mock_post.return_value = mock_resp

        with patch.dict(frappe.conf, {"groq_api_key": "gsk_test_valid_key"}):
            summary = generate_summary("Resume content with Python, SQL, and Frappe experience.")
            self.assertIn("Experienced Python and Frappe developer", summary)
            mock_post.assert_called_once()

    @patch("requests.post")
    def test_parse_resume_saves_groq_summary_to_job_applicant(self, mock_post):
        expected_summary = (
            "Seasoned software engineer with 5 years of Python and React experience. "
            "Proven track record designing reliable backend services and SQL databases. "
            "Strong fit for full-stack product development roles."
        )
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"choices": [{"message": {"content": expected_summary}}]}
        mock_post.return_value = mock_resp

        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
            tmp.write(b"Senior engineer with 5 years experience in Python, SQL, and React.")
            tmp_path = tmp.name

        try:
            with patch.dict(frappe.conf, {"groq_api_key": "gsk_test_valid_key"}):
                applicant = frappe.get_doc({
                    "doctype": "Job Applicant",
                    "applicant_name": "Groq Summary Candidate",
                    "email_id": "groq.summary@example.com",
                    "resume_attachment": tmp_path,
                }).insert(ignore_permissions=True)

                parse_resume(applicant.name)
                saved_summary = frappe.db.get_value("Job Applicant", applicant.name, "ai_summary")
                self.assertEqual(saved_summary, expected_summary)
        finally:
            os.remove(tmp_path)

    def test_generate_summary_edge_cases(self):
        self.assertEqual(generate_summary(""), "AI summary unavailable")
        self.assertEqual(generate_summary(None), "AI summary unavailable")
        with patch.dict(frappe.conf, {"groq_api_key": ""}):
            self.assertEqual(generate_summary("Valid resume text"), "AI summary unavailable")
