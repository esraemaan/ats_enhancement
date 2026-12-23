import os
import frappe
import requests

GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "llama-3.1-8b-instant"

def generate_summary(resume_text: str) -> str:
    """Call Groq API using site_config groq_api_key to generate a 3-sentence professional summary."""
    if not resume_text or not isinstance(resume_text, str) or not resume_text.strip():
        return "AI summary unavailable"

    api_key = (
        (frappe.conf.get("groq_api_key") if getattr(frappe, "conf", None) else None)
        or os.environ.get("GROQ_API_KEY")
    )
    if not api_key or api_key == "gsk_placeholder_replace_with_real_key":
        return "AI summary unavailable"

    try:
        response = requests.post(
            GROQ_CHAT_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": DEFAULT_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an HR assistant. Summarize the candidate's resume in exactly 3 concise, professional sentences.",
                    },
                    {
                        "role": "user",
                        "content": f"Summarise in 3 sentences:\n{resume_text[:2000]}",
                    },
                ],
                "temperature": 0.2,
            },
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
        summary = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
        return summary or "AI summary unavailable"
    except Exception:
        if hasattr(frappe, "log_error"):
            frappe.log_error(frappe.get_traceback(), "Groq AI Summary Error")
        return "AI summary unavailable"
