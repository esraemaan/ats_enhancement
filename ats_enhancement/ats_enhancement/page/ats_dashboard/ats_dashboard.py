import frappe

def fetch_top_applicants_by_opening(limit: int = 10) -> list[dict]:
    """Return active (Open) Job Openings with their top applicants ranked by ai_score descending."""
    job_openings = frappe.db.get_all(
        "Job Opening",
        filters={"status": "Open"},
        fields=["name", "job_title", "department", "designation"],
        order_by="modified desc",
    )
    for jo in job_openings:
        jo["top_applicants"] = frappe.db.get_all(
            "Job Applicant",
            filters={"job_title": jo["name"]},
            fields=["name", "applicant_name", "email_id", "ai_score", "average_interview_score", "status", "source_channel"],
            order_by="ai_score desc, modified desc",
            limit=limit,
        )
    return job_openings

def get_context(context):
    context.no_cache = 1
    context.job_openings = fetch_top_applicants_by_opening(limit=10)
    return context

@frappe.whitelist()
def get_dashboard_data():
    return fetch_top_applicants_by_opening(limit=10)
