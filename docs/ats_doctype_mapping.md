# Frappe HR ATS DocType Mapping

## 1. Entity Relationship Flow
```text
[Job Opening] (1) ──────< (Many) [Job Applicant] (1) ──────< (Many) [Interview]
                                        │
                                        └──────< (1..Many) [Job Offer] (formerly Offer Letter)
```

* **Job Opening -> Job Applicant:** One-to-Many (`Job Applicant.job_title` links to `Job Opening`).
* **Job Applicant -> Interview:** One-to-Many (`Interview.job_applicant` links to `Job Applicant`; `Interview.job_opening` also links directly to `Job Opening`).
* **Job Applicant -> Job Offer (Offer Letter):** One-to-Many (`Job Offer.job_applicant` links to `Job Applicant`). *(Note: In Frappe HR, "Offer Letter" was renamed to **Job Offer**).*

---

## 2. Core DocType Field Structures & Key Links

### A. Job Opening
* **Purpose:** Defines an open position, staffing plan link, and job description.
* **Key Fields:**
  * `job_title` (`Data`, Required) – Title of the vacant role
  * `designation` (`Link -> Designation`, Required) – Associated organizational role
  * `department` (`Link -> Department`) – Hiring department
  * `status` (`Select`: `Open`, `Closed`) – Current hiring status
  * `company` (`Link -> Company`, Required) – Hiring entity
  * `staffing_plan` (`Link -> Staffing Plan`) – Linked headcount plan
  * `description` (`Text Editor`) – Full job description & requirements (used for ATS skill/experience scoring)

### B. Job Applicant
* **Purpose:** Represents a candidate applying for a specific `Job Opening`.
* **Key Fields:**
  * `applicant_name` (`Data`, Required) – Candidate full name
  * `email_id` (`Data`, Required) – Candidate email address
  * `phone_number` (`Data`) – Contact number
  * `job_title` (`Link -> Job Opening`) – Target opening applied to
  * `designation` (`Link -> Designation`, Fetch From `job_title.designation`)
  * `status` (`Select`: `Open`, `Replied`, `Rejected`, `Hold`, `Accepted`) – Pipeline stage
  * `source` (`Link -> Job Applicant Source`) – Referral, website, LinkedIn, etc.
  * `resume_attachment` (`Attach`) – Uploaded CV/resume file
  * `resume_link` (`Data`) – External portfolio/resume URL
  * `cover_letter` (`Text`) – Candidate cover letter / summary text
  * `applicant_rating` (`Rating`) – Recruiter/ATS score rating

### C. Interview
* **Purpose:** Tracks scheduled interview rounds, interviewers, and feedback for a `Job Applicant`.
* **Key Fields:**
  * `interview_round` (`Link -> Interview Round`, Required) – Round definition (e.g., Technical, HR)
  * `job_applicant` (`Link -> Job Applicant`, Required) – Candidate being interviewed
  * `job_opening` (`Link -> Job Opening`, Fetch From `job_applicant.job_title`)
  * `designation` (`Link -> Designation`, Fetch From `job_applicant.designation`)
  * `scheduled_on` (`Date`, Required) – Interview date
  * `from_time` / `to_time` (`Time`, Required) – Scheduled time window
  * `status` (`Select`: `Pending`, `Under Review`, `Cleared`, `Rejected`) – Round outcome
  * `interview_details` (`Table -> Interview Detail`) – Child table listing assigned interviewers
  * `average_rating` (`Rating`) – Aggregated score from `Interview Feedback` records

### D. Job Offer (Offer Letter)
* **Purpose:** Formal employment offer extended to a selected `Job Applicant`.
* **Key Fields:**
  * `job_applicant` (`Link -> Job Applicant`, Required) – Selected candidate
  * `applicant_name` (`Data`, Fetch From `job_applicant.applicant_name`)
  * `applicant_email` (`Data`, Fetch From `job_applicant.email_id`)
  * `designation` (`Link -> Designation`, Required) – Offered role
  * `offer_date` (`Date`, Required) – Date offer is issued
  * `status` (`Select`: `Awaiting Response`, `Accepted`, `Rejected`) – Candidate decision
  * `company` (`Link -> Company`, Required) – Offering company
  * `offer_terms` (`Table -> Job Offer Term`) – Child table for compensation, probation, and benefits
  * `terms` (`Text Editor`) – Standard offer letter terms & conditions
