import frappe
from frappe.tests.utils import FrappeTestCase

class TestJobApplicantCustomFields(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def test_custom_fields_exist_and_save_values(self):
        meta = frappe.get_meta("Job Applicant")
        expected = {
            "ai_score": "Float",
            "ai_summary": "Text",
            "skills_extracted": "Table",
            "source_channel": "Select",
        }
        for fieldname, fieldtype in expected.items():
            df = meta.get_field(fieldname)
            self.assertIsNotNone(df, f"Missing custom field: {fieldname}")
            self.assertEqual(df.fieldtype, fieldtype)

        applicant = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Fixture Test Candidate",
            "email_id": "fixture.candidate@example.com",
            "ai_score": 88.5,
            "ai_summary": "Strong Python and Frappe developer.",
            "source_channel": "LinkedIn",
            "skills_extracted": [
                {"skill_name": "Python", "proficiency": "Advanced"},
                {"skill_name": "Frappe", "proficiency": "Intermediate"},
            ],
        }).insert(ignore_permissions=True)

        reloaded = frappe.get_doc("Job Applicant", applicant.name)
        self.assertEqual(reloaded.ai_score, 88.5)
        self.assertEqual(reloaded.source_channel, "LinkedIn")
        self.assertEqual(len(reloaded.skills_extracted), 2)
        self.assertEqual(reloaded.skills_extracted[0].skill_name, "Python")
