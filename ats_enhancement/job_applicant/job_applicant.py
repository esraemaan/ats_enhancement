import frappe
from ats_enhancement.utils.ai_service import generate_summary
from ats_enhancement.utils.resume_parser import extract_text_from_resume
from ats_enhancement.utils.parser import parse_resume
from ats_enhancement.utils.scorer import calculate_score

def on_update(doc, method=None):
    """Enqueue background resume parsing when a resume is attached and not yet scored."""
    if doc.get("resume_attachment") and not doc.get("ai_score"):
        frappe.enqueue(
            "ats_enhancement.job_applicant.job_applicant.process_applicant_resume",
            queue="short",
            job_applicant=doc.name,
            enqueue_after_commit=True,
        )

def process_applicant_resume(job_applicant: str):
    """Background worker to parse attached resume PDF, compute AI score/summary, and save skills."""
    if not job_applicant or not frappe.db.exists("Job Applicant", job_applicant):
        return None

    doc = frappe.get_doc("Job Applicant", job_applicant)
    if not doc.get("resume_attachment"):
        return None

    raw_text = extract_text_from_resume(doc.resume_attachment)
    if not raw_text:
        return None

    parsed = parse_resume(raw_text)

    job_reqs = {"skills": ["python", "sql", "frappe", "git"], "min_experience": 1.0}
    if doc.get("job_title") and frappe.db.exists("Job Opening", doc.job_title):
        opening_desc = frappe.db.get_value("Job Opening", doc.job_title, "description") or ""
        opening_parsed = parse_resume(opening_desc)
        if opening_parsed.skills:
            job_reqs["skills"] = opening_parsed.skills
        if opening_parsed.years_of_experience > 0:
            job_reqs["min_experience"] = opening_parsed.years_of_experience

    score = calculate_score(raw_text, job_reqs)
    summary = generate_summary(raw_text)

    doc.ai_score = score
    doc.ai_summary = summary
    doc.set("skills_extracted", [])
    for skill in parsed.skills:
        doc.append("skills_extracted", {"skill_name": skill, "proficiency": "Intermediate"})

    doc.save(ignore_permissions=True)
    return {"job_applicant": doc.name, "ai_score": score, "skills": parsed.skills}
