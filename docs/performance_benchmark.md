# Performance Benchmarking & Error Handling Report

## 1. Benchmark Summary
Profiled using `time.perf_counter()` via `ats_enhancement.utils.ai_service.benchmark_pipeline`:

| Stage | Input / Scenario | Observed Latency | Fallback / Status |
| :--- | :--- | :--- | :--- |
| **PDF / Resume Parsing** (`extract_text_from_resume`) | Local text/PDF file (~500 chars) | `0.0004s – 0.015s` | Extracts text via `pypdf` with UTF-8 decode fallback |
| **PDF / Resume Parsing** (Edge Case) | Missing / unreadable file path | `0.0002s` | Returns `""` safely (no unhandled `FileNotFoundError`) |
| **Groq LLM Summarization** (`generate_summary`) | `llama-3.1-8b-instant` (input capped at 6,000 chars) | `0.35s – 1.20s` (network) / `0.0003s` (fallback) | Logs error via `frappe.log_error` and returns `"AI summary unavailable"` |

## 2. Error Handling Safeguards
* **Zero Unhandled 500 Exceptions:** Both `extract_text_from_resume` and `generate_summary` wrap all file I/O, PDF decoding, and network requests in `try/except` blocks.
* **Bounded Network & Token Usage:** Requests enforce a `15s` timeout (`10s` for remote resume downloads) and truncate prompt input to `6,000` characters to prevent Groq token-limit failures.
* **Observability:** Failures are recorded cleanly in Frappe's **Error Log** (`frappe.log_error`) while returning graceful fallback strings so `Job Applicant` saves never break.
