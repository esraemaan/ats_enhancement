# ATS Enhancement (Frappe HR App)

Automated Applicant Tracking System (ATS) enhancements built on Frappe / ERPNext / HRMS.

## Key Features
- **Resume Parsing & Weighted Scoring:** Regex-based skill & experience extraction (`utils/parser.py`) and weighted scoring (`utils/scorer.py`) backed by typed DTOs (`dto.py`) and constants (`constants.py`).
- **AI Candidate Summarization & Benchmarking:** Fault-tolerant PDF text extraction and Groq LLM summarization (`utils/ai_service.py`) with latency profiling (`docs/performance_benchmark.md`) and zero unhandled `500` exceptions.
- **Interview Feedback Aggregation:** `ATS Interview Feedback` DocType with lifecycle hooks that automatically compute `average_interview_score` on `Job Applicant`.
- **Pipeline Configuration:** `ATS Dashboard Config` DocType for managing stage order, score thresholds, and auto-rejection cutoffs.
- **Job Applicant Custom Fields & Fixtures:** `AI Score`, `AI Summary`, `Skills Extracted`, and `Source Channel` exported in `ats_enhancement/fixtures/custom_field.json`.

## Documentation
- [System Architecture](./ARCHITECTURE.md)
- [Frappe HR ATS DocType Mapping](./docs/ats_doctype_mapping.md)
- [Performance Benchmarking Report](./docs/performance_benchmark.md)

## Related Internship Repository
- Earlier LMS Technical Design & Week 1 Setup Repo: [esraemaan/cynaris-internship-anjuman](https://github.com)
