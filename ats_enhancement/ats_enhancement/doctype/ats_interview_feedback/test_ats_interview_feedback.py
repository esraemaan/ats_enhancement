from frappe.tests.utils import FrappeTestCase
import frappe
from ats_enhancement.ats_enhancement.doctype.ats_interview_feedback.ats_interview_feedback import (
    compute_average_score,
)

class TestATSInterviewFeedback(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def test_compute_average_score_unit(self):
        self.assertEqual(compute_average_score([]), 0.0)
        self.assertEqual(compute_average_score([None]), 0.0)
        self.assertEqual(compute_average_score([80, 90]), 85.0)
        self.assertEqual(compute_average_score([85.5, 90.0, 77.0]), 84.17)

    def test_invalid_score_throws_validation_error(self):
        doc = frappe.get_doc({
            "doctype": "ATS Interview Feedback",
            "job_applicant": "FAKE-APPLICANT",
            "interviewer": "Administrator",
            "score": 120,
        })
        self.assertRaises(frappe.ValidationError, doc.validate)

        doc.score = -5
        self.assertRaises(frappe.ValidationError, doc.validate)

    def test_auto_compute_average_on_job_applicant(self):
        applicant = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Test ATS Candidate",
            "email_id": "test.ats.candidate@example.com",
        }).insert(ignore_permissions=True)

        fb1 = frappe.get_doc({
            "doctype": "ATS Interview Feedback",
            "job_applicant": applicant.name,
            "interviewer": "Administrator",
            "score": 80.0,
            "recommendation": "Hire",
        }).insert(ignore_permissions=True)

        self.assertEqual(frappe.db.get_value("Job Applicant", applicant.name, "average_interview_score"), 80.0)

        fb2 = frappe.get_doc({
            "doctype": "ATS Interview Feedback",
            "job_applicant": applicant.name,
            "interviewer": "Administrator",
            "score": 90.0,
            "recommendation": "Strong Hire",
        }).insert(ignore_permissions=True)

        self.assertEqual(frappe.db.get_value("Job Applicant", applicant.name, "average_interview_score"), 85.0)

        fb2.delete(ignore_permissions=True)
        self.assertEqual(frappe.db.get_value("Job Applicant", applicant.name, "average_interview_score"), 80.0)

        fb1.delete(ignore_permissions=True)
        self.assertEqual(frappe.db.get_value("Job Applicant", applicant.name, "average_interview_score"), 0.0)
