from unittest.mock import patch
import frappe
from frappe.tests.utils import FrappeTestCase
from ats_enhancement.utils.interview_scheduler import maybe_schedule_interview

class TestInterviewScheduler(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    @patch("frappe.sendmail")
    def test_high_score_creates_notification_log_and_sends_email(self, mock_sendmail):
        applicant = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "High Score Candidate",
            "email_id": f"highscore.{frappe.generate_hash(length=5)}@example.com",
            "ai_score": 88.0,
        }).insert(ignore_permissions=True)

        logs = frappe.get_all(
            "Notification Log",
            filters={"document_type": "Job Applicant", "document_name": applicant.name},
            fields=["name", "subject", "type"],
        )
        self.assertGreaterEqual(len(logs), 1)
        self.assertIn("High-score applicant: High Score Candidate", logs[0]["subject"])
        mock_sendmail.assert_called_once()

        # Edge case: re-saving with same score should not duplicate Notification Log entries
        created_again = maybe_schedule_interview(applicant)
        self.assertFalse(created_again)

    @patch("frappe.sendmail")
    def test_low_or_borderline_score_does_not_notify(self, mock_sendmail):
        applicant = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Borderline Candidate",
            "email_id": f"borderline.{frappe.generate_hash(length=5)}@example.com",
            "ai_score": 70.0,
        }).insert(ignore_permissions=True)

        logs = frappe.get_all(
            "Notification Log",
            filters={"document_type": "Job Applicant", "document_name": applicant.name},
        )
        self.assertEqual(len(logs), 0)
        mock_sendmail.assert_not_called()
