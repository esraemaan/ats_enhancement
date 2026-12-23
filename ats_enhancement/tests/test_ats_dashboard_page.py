import frappe
from frappe.tests.utils import FrappeTestCase
from ats_enhancement.ats_enhancement.page.ats_dashboard.ats_dashboard import (
    get_context,
    get_dashboard_data,
)

class TestATSDashboardPage(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def test_top_10_applicants_per_active_opening_and_excludes_closed(self):
        company = frappe.db.get_value("Company", {}, "name")
        if not company:
            company = frappe.get_doc({
                "doctype": "Company",
                "company_name": "ATS Test Corp",
                "abbr": "ATC",
                "default_currency": "INR",
                "country": "India",
            }).insert(ignore_permissions=True).name

        designation = frappe.db.get_value("Designation", {}, "name")
        if not designation:
            designation = frappe.get_doc({
                "doctype": "Designation",
                "designation_name": "Software Engineer",
            }).insert(ignore_permissions=True).name

        open_job = frappe.get_doc({
            "doctype": "Job Opening",
            "job_title": "Test ATS Python Lead",
            "status": "Open",
            "company": company,
            "designation": designation,
        }).insert(ignore_permissions=True)

        closed_job = frappe.get_doc({
            "doctype": "Job Opening",
            "job_title": "Test ATS Closed Role",
            "status": "Closed",
            "company": company,
            "designation": designation,
        }).insert(ignore_permissions=True)

        for i in range(1, 13):
            frappe.get_doc({
                "doctype": "Job Applicant",
                "applicant_name": f"Ranked Candidate {i}",
                "email_id": f"ranked.{i}.{frappe.generate_hash(length=4)}@example.com",
                "job_title": open_job.name,
                "ai_score": float(i * 8),
                "status": "Open",
            }).insert(ignore_permissions=True)

        ctx = frappe._dict()
        get_context(ctx)

        opening_names = [jo["name"] for jo in ctx.job_openings]
        self.assertIn(open_job.name, opening_names)
        self.assertNotIn(closed_job.name, opening_names)

        target_jo = next(jo for jo in ctx.job_openings if jo["name"] == open_job.name)
        top_list = target_jo["top_applicants"]
        self.assertEqual(len(top_list), 10)
        self.assertEqual(top_list[0]["ai_score"], 96.0)
        self.assertEqual(top_list[-1]["ai_score"], 24.0)

        api_data = get_dashboard_data()
        self.assertTrue(any(jo["name"] == open_job.name for jo in api_data))
