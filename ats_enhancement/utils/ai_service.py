import os
import time
import urllib.request
import frappe

GROQ_API_URL = "https://groq.com"
DEFAULT_GROQ_MODEL = "llama-3.1-8b-instant"


def extract_text_from_resume(resume_url: str) -> str:
    """Safely extract text from a local Frappe file path or HTTP URL without raising unhandled exceptions."""
    if not resume_url or not isinstance(resume_url, str):
        return ""

    try:
        file_bytes = b""
        if resume_url.startswith(("http://", "https://")):
            with urllib.request.urlopen(resume_url, timeout=10) as resp:
                file_bytes = resp.read()
        else:
            rel_path = resume_url.lstrip("/")
            candidate_paths = [
                resume_url,
                frappe.get_site_path("public", rel_path) if getattr(frappe, "local", None) else "",
                frappe.get_site_path(rel_path) if getattr(frappe, "local", None) else "",
            ]
            for path in candidate_paths:
                if path and os.path.isfile(path):
                    with open(path, "rb") as f:
                        file_bytes = f.read()
                    break

        if not file_bytes:
            return ""

        try:
            from pypdf import PdfReader
            import io

            reader = PdfReader(io.BytesIO(file_bytes))
            return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except Exception:
            return file_bytes.decode("utf-8", errors="ignore").strip()
    except Exception:
        if hasattr(frappe, "log_error"):
            frappe.log_error(frappe.get_traceback(), "Resume Parse Error")
        return ""


def generate_summary(text: str, api_key: str | None = None, timeout: int = 15) -> str:
    """Call Groq API to summarize resume text, catching all errors and returning a safe fallback."""
    if not text or not isinstance(text, str) or not text.strip():
        return "AI summary unavailable"

    try:
        key = api_key or os.environ.get("GROQ_API_KEY") or (
            frappe.conf.get("groq_api_key") if getattr(frappe, "conf", None) else None
        )
        if not key:
            raise ValueError("Missing GROQ_API_KEY configuration")

        import json

        payload = json.dumps({
            "model": DEFAULT_GROQ_MODEL,
            "messages": [
                {"role": "system", "content": "Summarize candidate skills and experience in 2 concise sentences."},
                {"role": "user", "content": text[:6000]},
            ],
            "temperature": 0.2,
        }).encode("utf-8")

        req = urllib.request.Request(
            GROQ_API_URL,
            data=payload,
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            summary = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            return summary or "AI summary unavailable"
    except Exception:
        if hasattr(frappe, "log_error"):
            frappe.log_error(frappe.get_traceback(), "AI Summary Error")
        return "AI summary unavailable"


def benchmark_pipeline(resume_url: str, api_key: str | None = None) -> dict:
    """Profile PDF parsing and Groq summary latency and return structured benchmark metrics."""
    parse_start = time.perf_counter()
    text = extract_text_from_resume(resume_url)
    parse_seconds = round(time.perf_counter() - parse_start, 4)

    ai_start = time.perf_counter()
    summary = generate_summary(text, api_key=api_key)
    ai_seconds = round(time.perf_counter() - ai_start, 4)

    return {
        "parse_seconds": parse_seconds,
        "ai_seconds": ai_seconds,
        "total_seconds": round(parse_seconds + ai_seconds, 4),
        "text_length": len(text),
        "summary": summary,
    }
