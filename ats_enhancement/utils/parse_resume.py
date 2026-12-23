import frappe
from ats_enhancement.utils.ai_service import generate_summary
from ats_enhancement.utils.resume_parser import extract_text_from_resume
from ats_enhancement.utils.scorer import calculate_score, extract_years_experience
from ats_enhancement.utils.skill_extractor import SKILLS_LIST, extract_skills

def parse_resume(job_applicant: str):
    """Queue worker: extract resume text, compute AI score & summary, and persist onto Job Applicant."""
    if not job_applicant or not frappe.db.exists("Job Applicant", job_applicant):
        return None

    doc = frappe.get_doc("Job Applicant", job_applicant)
    if not doc.get("resume_attachment"):
        return None

    text = extract_text_from_resume(doc.resume_attachment)
    if not text:
        return None

    skills = extract_skills(text)

    job_requirements = {"skills": skills or SKILLS_LIST, "min_experience": 5.0}
    if doc.get("job_title") and frappe.db.exists("Job Opening", doc.job_title):
        opening_desc = frappe.db.get_value("Job Opening", doc.job_title, "description") or ""
        opening_skills = extract_skills(opening_desc)
        opening_exp = extract_years_experience(opening_desc)
        if opening_skills:
            job_requirements["skills"] = opening_skills
        if opening_exp > 0:
            job_requirements["min_experience"] = opening_exp

    score = calculate_score(text, job_requirements)

    llm_summary = generate_summary(text)
    if llm_summary and llm_summary != "AI summary unavailable":
        summary = llm_summary
    else:
        skills_preview = ", ".join(skills[:5]) if skills else "None detected"
        summary = f"Skills: {skills_preview}. Score: {score}"

    doc.ai_score = score
    doc.ai_summary = summary
    doc.set("skills_extracted", [])
    for skill in skills:
        doc.append("skills_extracted", {"skill_name": skill, "proficiency": "Intermediate"})

    doc.save(ignore_permissions=True)
    if not getattr(frappe.flags, "in_test", False):
        frappe.db.commit()

    return {"job_applicant": doc.name, "ai_score": score, "ai_summary": summary, "skills": skills}
