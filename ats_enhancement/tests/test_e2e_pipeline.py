import io
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
import frappe
from frappe.tests.utils import FrappeTestCase
from ats_enhancement.api import bulk_import_resumes
from ats_enhancement.ats_enhancement.page.ats_dashboard.ats_dashboard import get_dashboard_data
from ats_enhancement.tests.test_resume_parser import _build_minimal_pdf
from ats_enhancement.utils.parse_resume import parse_resume

class _SingleFileStorage:
    def __init__(self, items):
        self._items = items

    def getlist(self, key):
        return self._items if key == "file" else []

class TestEndToEndATSPipeline(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def _ensure_company_and_designation(self):
        company = frappe.db.get_value("Company", {}, "name")
        if not company:
            company = frappe.get_doc({
                "doctype": "Company",
                "company_name": "E2E ATS Corp",
                "abbr": "EAC",
                "default_currency": "INR",
                "country": "India",
            }).insert(ignore_permissions=True).name

        designation = frappe.db.get_value("Designation", {}, "name")
        if not designation:
            designation = frappe.get_doc({
                "doctype": "Designation",
                "designation_name": "Backend Engineer",
            }).insert(ignore_permissions=True).name

        return company, designation

    @patch("requests.post")
    def test_full_pipeline_upload_parse_summary_score_dashboard(self, mock_post):
        expected_summary = (
            "Experienced backend engineer with 5 years of Python, SQL, and Docker expertise. "
            "Demonstrated strong delivery in Frappe and REST API systems. "
            "Recommended for technical screening."
        )
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"choices": [{"message": {"content": expected_summary}}]}
        mock_post.return_value = mock_resp

        company, designation = self._ensure_company_and_designation()
        job_opening = frappe.get_doc({
            "doctype": "Job Opening",
            "job_title": "E2E Senior Python Developer",
            "status": "Open",
            "company": company,
            "designation": designation,
            "description": "Looking for Python, SQL, Docker, and Git with 5 years experience.",
        }).insert(ignore_permissions=True)

        # Stage 1: Upload PDF resume via bulk_import_resumes
        pdf_bytes = _build_minimal_pdf("Hajira Anjum - 5 years experience in Python, SQL, Docker, Git")
        upload = SimpleNamespace(filename="hajira_e2e_resume.pdf", stream=io.BytesIO(pdf_bytes))

        with patch.dict(frappe.conf, {"groq_api_key": "gsk_e2e_valid_key"}):
            with patch("frappe.enqueue") as mock_enqueue:
                with patch.object(frappe, "request", SimpleNamespace(files=_SingleFileStorage([upload]))):
                    import_res = bulk_import_resumes()

                # Stage 2: Verify background job trigger fired on save
                self.assertEqual(import_res["created"], 1)
                applicant_name = import_res["names"][0]
                mock_enqueue.assert_called()

            # Stage 3 & 4: Verify ai_score, ai_summary, and skills_extracted persisted
            applicant = frappe.get_doc("Job Applicant", applicant_name)
            applicant.job_title = job_opening.name
            applicant.save(ignore_permissions=True)
            parse_resume(applicant.name)

            reloaded = frappe.get_doc("Job Applicant", applicant.name)
            self.assertEqual(reloaded.ai_score, 100.0)
            self.assertEqual(reloaded.ai_summary, expected_summary)
            extracted = [row.skill_name for row in reloaded.skills_extracted]
            self.assertEqual(extracted, ["Python", "SQL", "Docker", "Git"])

            # Stage 5: Verify applicant appears ranked on ATS Dashboard
            dashboard = get_dashboard_data()
            opening_entry = next((jo for jo in dashboard if jo["name"] == job_opening.name), None)
            self.assertIsNotNone(opening_entry)
            ranked_names = [a["name"] for a in opening_entry["top_applicants"]]
            self.assertIn(applicant.name, ranked_names)
            self.assertEqual(opening_entry["top_applicants"][0]["ai_score"], 100.0)
