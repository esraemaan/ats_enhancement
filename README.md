# ATS Enhancement (Frappe HR App)

Automated Applicant Tracking System (ATS) enhancements built on Frappe / ERPNext / HRMS.

## Key Features
- **Resume Parsing & Weighted Scoring:** Page-by-page PDF text extraction (`pdfplumber`), boundary-aware skill matching (`utils/skill_extractor.py`), and 50/50 skills-and-experience scoring (`0–100`) (`utils/scorer.py`).
- **AI Candidate Summarization & Benchmarking:** Groq LLM (`llama-3.1-8b-instant`) 3-sentence candidate summaries (`utils/ai_summary.py`) with `site_config.json` key management, `try/except` resilience (`utils/ai_service.py`), and latency benchmarks (`docs/performance_benchmark.md`).
- **Automated Hiring Pipeline Rules:**
  - Background queue processing (`frappe.enqueue`) upon resume PDF upload (`job_applicant/job_applicant.py`).
  - Auto-rejection with audit timeline comments when `ai_score < auto_reject_below` (`ATS Dashboard Config`).
  - Auto-notification to HR inbox (`Notification Log`) and email alert when `ai_score > 70` (`utils/interview_scheduler.py`).
- **Recruiter UI & Reporting:**
  - **Bulk Import Resumes** and **Export Shortlisted CSV** (`ai_score >= 60`) toolbar actions in `Job Applicant` List View (`public/js/job_applicant_list.js`).
  - **ATS Scoring Dashboard** (`/app/ats-dashboard`) ranking the top 10 applicants per active `Job Opening`.
  - **ATS Interview Feedback** DocType automatically recalculating `average_interview_score` on `Job Applicant`.

---

## API Endpoints

All endpoints are whitelisted under `ats_enhancement` and accessible via `/api/method/<method_path>`:

### 1. Bulk Import Resumes
- **Method:** `POST /api/method/ats_enhancement.api.bulk_import_resumes`
- **Auth:** Logged-in HR User / System Manager (`multipart/form-data`)
- **Parameters:**
  - `file`: One or more `.pdf` resume files (`files.getlist("file")`).
- **Behavior:** Creates a `Job Applicant` (`status = "Open"`), attaches each PDF privately (`/private/files/...`), and runs `parse_resume` to populate `ai_score`, `ai_summary`, and `skills_extracted`.
- **Sample Response:**
  ```json
  {
    "message": {
      "created": 2,
      "names": ["HR-APP-2026-00001", "HR-APP-2026-00002"]
    }
  }
  ```

### 2. Export Shortlisted Candidates to CSV
- **Method:** `GET /api/method/ats_enhancement.api.export_shortlisted`
- **Auth:** Logged-in HR User / System Manager
- **Query Parameters:**
  - `min_score` *(float, optional, default `60.0`)*: Minimum `ai_score` threshold.
- **Behavior:** Queries `Job Applicant` records with `ai_score >= min_score` ordered by `ai_score desc` and returns a CSV string (`name,applicant_name,email_id,ai_score,status`).
- **Sample Response:**
  ```csv
  name,applicant_name,email_id,ai_score,status
  HR-APP-2026-00001,Jane Doe,jane@example.com,92.5,Open
  ```

### 3. ATS Scoring Dashboard Data
- **Method:** `GET /api/method/ats_enhancement.ats_enhancement.page.ats_dashboard.ats_dashboard.get_dashboard_data`
- **Auth:** Logged-in HR User / HR Manager / System Manager
- **Behavior:** Returns all active (`status = "Open"`) `Job Opening` records with their top 10 `Job Applicant` entries ranked descending by `ai_score`.
- **Sample Response:**
  ```json
  {
    "message": [
      {
        "name": "HR-OPN-2026-00001",
        "job_title": "Senior Python Developer",
        "department": "Engineering",
        "top_applicants": [
          {
            "name": "HR-APP-2026-00001",
            "applicant_name": "Jane Doe",
            "ai_score": 92.5,
            "average_interview_score": 88.0,
            "status": "Open"
          }
        ]
      }
    ]
  }
  ```

---

## Documentation
- [System Architecture](./ARCHITECTURE.md)
- [Frappe HR ATS DocType Mapping](./docs/ats_doctype_mapping.md)
- [Performance Benchmarking Report](./docs/performance_benchmark.md)
- [Week 1 Dev Journal](./docs/week1_dev_journal.md)
- [End-to-End Pipeline Test Report](./docs/e2e_test_report.md)
