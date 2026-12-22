import frappe
from frappe.model.document import Document

class ATSInterviewFeedback(Document):
    def validate(self):
        if self.score is not None and (self.score < 0 or self.score > 100):
            frappe.throw("Interview score must be between 0 and 100.")

    def on_update(self):
        update_applicant_average_score(self.job_applicant)

    def on_trash(self):
        update_applicant_average_score(self.job_applicant, exclude_name=self.name)

def compute_average_score(scores: list[float]) -> float:
    valid_scores = [float(s) for s in scores if s is not None]
    if not valid_scores:
        return 0.0
    return round(sum(valid_scores) / len(valid_scores), 2)

def update_applicant_average_score(job_applicant: str, exclude_name: str | None = None) -> float:
    if not job_applicant or not frappe.db.exists("Job Applicant", job_applicant):
        return 0.0

    filters = {"job_applicant": job_applicant}
    if exclude_name:
        filters["name"] = ["!=", exclude_name]

    rows = frappe.get_all(
        "ATS Interview Feedback",
        filters=filters,
        pluck="score",
    )
    avg = compute_average_score(rows)
    frappe.db.set_value("Job Applicant", job_applicant, "average_interview_score", avg, update_modified=False)
    return avg
