import frappe
from ats_enhancement.utils.parse_resume import parse_resume as process_applicant_resume

def on_update(doc, method=None):
    """Enqueue background resume parsing when a resume is attached and not yet scored."""
    if doc.get("resume_attachment") and not doc.get("ai_score"):
        frappe.enqueue(
            "ats_enhancement.utils.parse_resume",
            queue="short",
            job_applicant=doc.name,
            enqueue_after_commit=True,
        )
