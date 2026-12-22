import frappe
from frappe.tests.utils import FrappeTestCase

class TestATSDashboardConfig(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def test_create_valid_dashboard_configs(self):
        doc1 = frappe.get_doc({
            "doctype": "ATS Dashboard Config",
            "stage_name": "Test Stage One",
            "stage_order": 1,
            "is_active": 1,
            "min_score_threshold": 60.0,
            "auto_reject_below": 35.0,
            "skill_weight": 0.7,
            "experience_weight": 0.3,
        }).insert(ignore_permissions=True)

        self.assertEqual(doc1.stage_name, "Test Stage One")
        self.assertEqual(doc1.min_score_threshold, 60.0)

    def test_invalid_thresholds_raise_validation_error(self):
        doc_inverted = frappe.get_doc({
            "doctype": "ATS Dashboard Config",
            "stage_name": "Invalid Threshold Stage",
            "stage_order": 2,
            "min_score_threshold": 40.0,
            "auto_reject_below": 70.0,
        })
        self.assertRaises(frappe.ValidationError, doc_inverted.validate)

        doc_out_of_range = frappe.get_doc({
            "doctype": "ATS Dashboard Config",
            "stage_name": "Out Of Range Stage",
            "stage_order": 3,
            "min_score_threshold": 120.0,
            "auto_reject_below": 20.0,
        })
        self.assertRaises(frappe.ValidationError, doc_out_of_range.validate)
