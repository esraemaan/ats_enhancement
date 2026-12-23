import os
import frappe
import pdfplumber

def resolve_resume_path(file_url: str) -> str:
    """Resolve a Frappe file URL (/files/... or /private/files/...) or direct filesystem path."""
    if not file_url or not isinstance(file_url, str):
        return ""

    if os.path.isfile(file_url):
        return file_url

    clean_rel = file_url.lstrip("/")
    if getattr(frappe, "local", None) and getattr(frappe.local, "site", None):
        if clean_rel.startswith("private/"):
            candidate = frappe.get_site_path(clean_rel)
        else:
            candidate = frappe.get_site_path("public", clean_rel)
        if os.path.isfile(candidate):
            return candidate

    return ""

def extract_text_from_resume(file_url: str) -> str:
    """Extract text across all pages of a PDF resume using pdfplumber."""
    file_path = resolve_resume_path(file_url)
    if not file_path:
        return ""

    try:
        pages_text = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    pages_text.append(page_text.strip())
        return "\n".join(pages_text).strip()
    except Exception:
        try:
            with open(file_path, "rb") as f:
                return f.read().decode("utf-8", errors="ignore").strip()
        except Exception:
            if hasattr(frappe, "log_error"):
                frappe.log_error(frappe.get_traceback(), "PDF Resume Extraction Error")
            return ""
