# Week 1 Dev Journal — ATS Enhancement (Frappe HR)

## 1. Architecture Summary
Over Week 1, we designed and built **`ats_enhancement`**, a modular Frappe HR extension layered cleanly over standard HRMS DocTypes (`Job Opening`, `Job Applicant`, `Interview`, and `Job Offer`):
- **Pure Core Layer (`constants.py`, `dto.py`, `utils/parser.py`, `utils/scorer.py`):** Decouples regex-based skill/experience parsing and weighted candidate scoring from Frappe ORM models using typed dataclasses (`ParsedResumeDTO`, `JobRequirementDTO`, `ScoreResultDTO`).
- **Schema & Customizations (`setup.py`, `fixtures/custom_field.json`, `utils/schema_mapper.py`):** Extends `Job Applicant` with `AI Score`, `AI Summary`, `Skills Extracted` (`Applicant Skill` child table), `Source Channel`, and read-only `Average Interview Score`.
- **Custom DocTypes & Hooks:**
  - `ATS Interview Feedback`: Validates `0–100` interview scores and uses `on_update` / `on_trash` hooks to automatically recompute `Job Applicant.average_interview_score`.
  - `ATS Dashboard Config`: Stores active hiring pipeline stages, scoring weights, and auto-rejection cutoffs with threshold validation (`auto_reject_below <= min_score_threshold`).
- **Fault-Tolerant AI & Benchmarking (`utils/ai_service.py`):** Profiles PDF extraction and Groq LLM summarization (`llama-3.1-8b-instant`) with bounded timeouts, `frappe.log_error` observability, and graceful fallbacks (`"AI summary unavailable"`) preventing unhandled `500` errors.

## 2. Week 1 Build Plan & Execution Log
- **Day 1:** Refactored parser, scorer, DTOs, and constants; achieved **100% unit test coverage** on core parsing and scoring modules.
- **Day 2:** Mapped standard Frappe HR ATS DocTypes (`docs/ats_doctype_mapping.md`) and built `ATS Interview Feedback` with automatic `average_interview_score` aggregation on `Job Applicant`.
- **Day 3:** Added custom fields and the `Applicant Skill` child table to `Job Applicant`, exported `custom_field.json` fixtures, and implemented performance benchmarking + `try/except` error handling around PDF parsing and Groq API calls.
- **Day 4:** Created `ATS Dashboard Config` DocType, seeded 2 default pipeline stage records (`Resume Screening`, `Technical Round`), and authored `ARCHITECTURE.md` and `README.md`.
- **Day 5:** Verified all **24 automated unit tests** pass across the app, committed all Week 1 changes to GitHub (`esraemaan/ats_enhancement`), and documented the architecture and build plan.

## 3. Next Steps (Week 2 Build Plan)
1. Wire `ai_service.py` and `scorer.py` into `Job Applicant` document hooks (`after_insert` / background queue via `frappe.enqueue`) to auto-populate `ai_score`, `ai_summary`, and `skills_extracted` upon resume upload.
2. Apply `ATS Dashboard Config` stage thresholds to automate candidate stage transitions and shortlisting alerts.
3. Build a recruiter dashboard view / custom report to rank applicants per `Job Opening`.
