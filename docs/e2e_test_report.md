# Week 3 Day 5 — End-to-End Integration Test Report

## Pipeline Verification Checklist (`upload -> parse -> AI summary -> score -> dashboard`)

| Stage | Verification Check | Expected Outcome | Status |
| :--- | :--- | :--- | :--- |
| **1. Resume Upload** | Upload PDF resume via `bulk_import_resumes` / `Job Applicant` attachment | `Job Applicant` created with private PDF attached under `/private/files/` | **PASS** |
| **2. Queue Trigger** | `Job Applicant.on_update` fires on save with attachment | `frappe.enqueue("ats_enhancement.utils.parse_resume", queue="short", enqueue_after_commit=True)` triggered | **PASS** |
| **3. Text & Skill Extraction** | `pdfplumber` extracts text & `skill_extractor` matches keywords | Extracted text and matched skills (`Python`, `SQL`, `Docker`, `Git`) saved to `skills_extracted` | **PASS** |
| **4. AI Summary & Scoring** | Groq API generates 3-sentence summary & `calculate_score` computes 0–100 score | `ai_score = 100.0` and `ai_summary` persisted on `Job Applicant` | **PASS** |
| **5. ATS Dashboard Display** | `ats-dashboard` (`get_dashboard_data` / `get_context`) loads active `Job Opening` | Applicant appears in Top 10 list ranked descending by `ai_score` | **PASS** |

## Execution Command
```bash
bench --site ats.local run-tests --app ats_enhancement
```
