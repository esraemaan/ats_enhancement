import frappe

HIGH_SCORE_THRESHOLD = 70.0

def get_hr_recipients() -> list[str]:
    """Return active HR Manager / HR User email IDs, falling back to Administrator."""
    hr_users = frappe.get_all(
        "Has Role",
        filters={"role": ["in", ["HR Manager", "HR User"]], "parenttype": "User"},
        pluck="parent",
    )
    enabled_emails = []
    for user in set(hr_users):
        if user and user != "Guest" and frappe.db.get_value("User", user, "enabled"):
            enabled_emails.append(user)

    if not enabled_emails:
        enabled_emails = ["Administrator"]
    return sorted(enabled_emails)

def maybe_schedule_interview(doc) -> bool:
    """Create a Frappe Notification Log entry and send HR alert when ai_score > 70."""
    score = float(doc.get("ai_score") or 0.0)
    if score <= HIGH_SCORE_THRESHOLD:
        return False

    subject = f"High-score applicant: {doc.applicant_name or doc.name} ({score})"
    message = (
        f"Applicant <b>{doc.applicant_name or doc.name}</b> achieved an AI Score of "
        f"<b>{score}</b> (above {HIGH_SCORE_THRESHOLD}). Consider scheduling an interview."
    )

    recipients = get_hr_recipients()
    created_any = False

    for user in recipients:
        already_notified = frappe.db.exists(
            "Notification Log",
            {
                "document_type": "Job Applicant",
                "document_name": doc.name,
                "for_user": user,
                "subject": subject,
            },
        )
        if already_notified:
            continue

        frappe.get_doc({
            "doctype": "Notification Log",
            "subject": subject,
            "email_content": message,
            "for_user": user,
            "type": "Alert",
            "document_type": "Job Applicant",
            "document_name": doc.name,
        }).insert(ignore_permissions=True)
        created_any = True

    email_recipients = [u for u in recipients if "@" in u] or ["hr@company.com"]
    try:
        frappe.sendmail(
            recipients=email_recipients,
            subject=subject,
            message=message,
            delayed=True,
        )
    except Exception:
        if hasattr(frappe, "log_error"):
            frappe.log_error(frappe.get_traceback(), "Interview Suggestion Email Error")

    return created_any
