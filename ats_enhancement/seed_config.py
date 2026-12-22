import frappe

def seed_default_configs():
    records = [
        {
            "stage_name": "Resume Screening",
            "stage_order": 1,
            "is_active": 1,
            "min_score_threshold": 60.0,
            "auto_reject_below": 35.0,
            "skill_weight": 0.7,
            "experience_weight": 0.3,
        },
        {
            "stage_name": "Technical Round",
            "stage_order": 2,
            "is_active": 1,
            "min_score_threshold": 75.0,
            "auto_reject_below": 50.0,
            "skill_weight": 0.6,
            "experience_weight": 0.4,
        },
    ]
    for rec in records:
        if not frappe.db.exists("ATS Dashboard Config", rec["stage_name"]):
            frappe.get_doc({"doctype": "ATS Dashboard Config", **rec}).insert(ignore_permissions=True)
    frappe.db.commit()
    return frappe.get_all("ATS Dashboard Config", fields=["stage_name", "stage_order", "min_score_threshold", "auto_reject_below", "is_active"])
