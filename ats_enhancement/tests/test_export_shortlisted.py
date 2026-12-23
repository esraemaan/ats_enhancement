import csv
import io
import frappe
from frappe.tests.utils import FrappeTestCase
from ats_enhancement.api import export_shortlisted

class TestExportShortlistedCSV(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def test_export_shortlisted_filters_above_60_and_orders_desc(self):
        high = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Shortlist Alpha",
            "email_id": f"alpha.{frappe.generate_hash(length=5)}@example.com",
            "ai_score": 92.5,
            "status": "Open",
        }).insert(ignore_permissions=True)

        borderline = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Shortlist Beta",
            "email_id": f"beta.{frappe.generate_hash(length=5)}@example.com",
            "ai_score": 60.0,
            "status": "Open",
        }).insert(ignore_permissions=True)

        low = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": "Not Shortlisted Gamma",
            "email_id": f"gamma.{frappe.generate_hash(length=5)}@example.com",
            "ai_score": 45.0,
            "status": "Open",
        }).insert(ignore_permissions=True)

        csv_text = export_shortlisted()
        rows = list(csv.DictReader(io.StringIO(csv_text)))
        exported_names = [r["name"] for r in rows]

        self.assertIn(high.name, exported_names)
        self.assertIn(borderline.name, exported_names)
        self.assertNotIn(low.name, exported_names)
        self.assertLess(exported_names.index(high.name), exported_names.index(borderline.name))

    def test_export_shortlisted_empty_returns_header_only(self):
        csv_text = export_shortlisted(min_score=999.0)
        lines = [line.strip() for line in csv_text.strip().splitlines()]
        self.assertEqual(lines, ["name,applicant_name,email_id,ai_score,status"])
