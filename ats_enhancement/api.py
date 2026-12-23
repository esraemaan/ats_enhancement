import os
import frappe
from frappe.utils.file_manager import save_file

@frappe.whitelist()
def bulk_import_resumes():
    """Accept an uploaded resume PDF via FileUploader, create a Job Applicant, and attach the file."""
    uploaded_file = frappe.request.files.get("file") if getattr(frappe, "request", None) else None
    if not uploaded_file:
        frappe.throw("No resume file uploaded.")

    filename = uploaded_file.filename or "resume.pdf"
    if not filename.lower().endswith(".pdf"):
        frappe.throw("Only PDF resumes are supported.")

    base_name = os.path.splitext(filename)[0].replace("_", " ").replace("-", " ").strip().title() or "Candidate"
    slug = "".join(ch.lower() if ch.isalnum() else "." for ch in base_name).strip(".") or "candidate"
    email_id = f"{slug}.{frappe.generate_hash(length=5)}@imported.local"

    applicant = frappe.get_doc({
        "doctype": "Job Applicant",
        "applicant_name": base_name,
        "email_id": email_id,
        "source_channel": "Direct",
    }).insert(ignore_permissions=True)

    file_doc = save_file(
        fname=filename,
        content=uploaded_file.stream.read(),
        dt="Job Applicant",
        dn=applicant.name,
        is_private=0,
    )

    applicant.resume_attachment = file_doc.file_url
    applicant.save(ignore_permissions=True)

    return {
        "job_applicant": applicant.name,
        "applicant_name": applicant.applicant_name,
        "file_url": file_doc.file_url,
    }
