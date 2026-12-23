import frappe
from frappe.tests.utils import FrappeTestCase

class TestAutoRejectLowScorers(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def _ensure_threshold_config(self, threshold: float = 35.0):
        frappe.db.sql("UPDATE `tabATS Dashboard Config` SET is_active = 0")
        frappe.get_doc({
            "doctype": "ATS Dashboard Config",
            "stage_name": f"AutoReject Test Stage {frappe.generate_hash(length=4)}",
            "stage_order": 1,
            "is_active": 1,
            "min_score_threshold": 60.0,
            "auto_reject_below": threshold,
        }).insert(ignore_permissions=True)

    def test_auto_rejects_applicant_below_threshold_with_comment(self):
        self._ensure_threshold_config(threshold=35.0)

        applicant = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Low Score Candidate",
            "email_id": f"lowscore.{frappe.generate_hash(length=5)}@example.com",
            "ai_score": 18.5,
            "status": "Open",
        }).insert(ignore_permissions=True)

        reloaded = frappe.get_doc("Job Applicant", applicant.name)
        self.assertEqual(reloaded.status, "Rejected")

        comments = frappe.get_all(
            "Comment",
            filters={
                "reference_doctype": "Job Applicant",
                "reference_name": applicant.name,
                "comment_type": "Comment",
            },
            pluck="content",
        )
        self.assertTrue(any("Auto-rejected: AI score 18.5 below threshold 35.0" in c for c in comments))

    def test_does_not_reject_unscored_or_passing_applicants(self):
        self._ensure_threshold_config(threshold=35.0)

        unscored = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Unscored Candidate",
            "email_id": f"unscored.{frappe.generate_hash(length=5)}@example.com",
            "ai_score": 0.0,
            "status": "Open",
        }).insert(ignore_permissions=True)
        self.assertEqual(unscored.status, "Open")

        passing = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Passing Candidate",
            "email_id": f"passing.{frappe.generate_hash(length=5)}@example.com",
            "ai_score": 35.0,
            "status": "Open",
        }).insert(ignore_permissions=True)
        self.assertEqual(passing.status, "Open")
