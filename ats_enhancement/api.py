import os
import frappe
from frappe.utils.file_manager import save_file
from ats_enhancement.utils.parse_resume import parse_resume

@frappe.whitelist()
def bulk_import_resumes():
    """Create a Job Applicant record for each uploaded PDF resume, attach the file, and score it."""
    files = []
    if getattr(frappe, "request", None) and getattr(frappe.request, "files", None):
        if hasattr(frappe.request.files, "getlist"):
            files = frappe.request.files.getlist("file")
        elif "file" in frappe.request.files:
            val = frappe.request.files["file"]
            files = val if isinstance(val, list) else [val]

    if not files:
        frappe.throw("No resume files uploaded.")

    created = []
    for uploaded_file in files:
        filename = getattr(uploaded_file, "filename", None) or "resume.pdf"
        if not filename.lower().endswith(".pdf"):
            frappe.throw(f"Only PDF resumes are supported: {filename}")

        stream = getattr(uploaded_file, "stream", uploaded_file)
        content = stream.read()
        if not content:
            continue

        base_name = os.path.splitext(filename)[0].replace("_", " ").replace("-", " ").strip().title() or "Candidate"
        slug = "".join(ch.lower() if ch.isalnum() else "." for ch in base_name).strip(".") or "candidate"
        email_id = f"{slug}.{frappe.generate_hash(length=5)}@imported.local"

        applicant = frappe.get_doc({
            "doctype": "Job Applicant",
            "applicant_name": base_name,
            "email_id": email_id,
            "status": "Open",
            "source_channel": "Direct",
        }).insert(ignore_permissions=True)

        file_doc = save_file(
            fname=filename,
            content=content,
            dt="Job Applicant",
            dn=applicant.name,
            is_private=1,
        )

        applicant.resume_attachment = file_doc.file_url
        applicant.save(ignore_permissions=True)
        parse_resume(applicant.name)
        created.append(applicant.name)

    if not getattr(frappe.flags, "in_test", False):
        frappe.db.commit()

    return {"created": len(created), "names": created}

import csv
import io

@frappe.whitelist()
def export_shortlisted(min_score: float = 60.0) -> str:
    """Export Job Applicants with ai_score >= min_score (default 60) as a CSV string."""
    threshold = float(min_score) if min_score is not None else 60.0
    data = frappe.db.get_all(
        "Job Applicant",
        filters=[["ai_score", ">=", threshold]],
        fields=["name", "applicant_name", "email_id", "ai_score", "status"],
        order_by="ai_score desc",
    )

    output = io.StringIO()
    fieldnames = ["name", "applicant_name", "email_id", "ai_score", "status"]
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows([dict(row) for row in data])
    return output.getvalue()
