import frappe
from ats_enhancement.utils.interview_scheduler import maybe_schedule_interview
from ats_enhancement.utils.parse_resume import parse_resume as process_applicant_resume

DEFAULT_AUTO_REJECT_THRESHOLD = 20.0

def get_auto_reject_threshold() -> float:
    """Fetch the active auto_reject_below threshold from ATS Dashboard Config (default 20.0)."""
    if not frappe.db.exists("DocType", "ATS Dashboard Config"):
        return DEFAULT_AUTO_REJECT_THRESHOLD

    meta = frappe.get_meta("ATS Dashboard Config")
    if meta.issingle:
        val = frappe.db.get_single_value("ATS Dashboard Config", "auto_reject_below")
        return float(val) if val is not None else DEFAULT_AUTO_REJECT_THRESHOLD

    rows = frappe.get_all(
        "ATS Dashboard Config",
        filters={"is_active": 1},
        fields=["auto_reject_below"],
        order_by="stage_order asc",
        limit=1,
    )
    if rows and rows[0].get("auto_reject_below") is not None:
        return float(rows[0]["auto_reject_below"])

    return DEFAULT_AUTO_REJECT_THRESHOLD

def auto_reject_if_low(doc, method=None) -> bool:
    """Auto-reject Job Applicant and add a timeline comment if ai_score is set and below threshold."""
    score = doc.get("ai_score")
    if score is None or float(score) <= 0:
        return False

    threshold = get_auto_reject_threshold()
    if float(score) < threshold and doc.status != "Rejected":
        doc.status = "Rejected"
        comment_text = f"Auto-rejected: AI score {float(score)} below threshold {threshold}"
        if doc.is_new():
            doc._pending_auto_reject_comment = comment_text
        else:
            doc.add_comment("Comment", comment_text)
        return True

    return False

def after_insert(doc, method=None):
    """Flush any pending auto-reject comment after initial document insert."""
    pending = getattr(doc, "_pending_auto_reject_comment", None)
    if pending:
        doc.add_comment("Comment", pending)
        doc._pending_auto_reject_comment = None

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
