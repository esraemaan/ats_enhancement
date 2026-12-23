import frappe
from ats_enhancement.utils.interview_scheduler import maybe_schedule_interview
from ats_enhancement.utils.parse_resume import parse_resume as process_applicant_resume

def on_update(doc, method=None):
    """Enqueue resume parsing on attachment upload and notify HR when ai_score > 70."""
    if doc.get("resume_attachment") and not doc.get("ai_score"):
        frappe.enqueue(
            "ats_enhancement.utils.parse_resume",
            queue="short",
            job_applicant=doc.name,
            enqueue_after_commit=True,
        )

    maybe_schedule_interview(doc)
