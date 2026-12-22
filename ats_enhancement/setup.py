from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

def after_migrate():
    create_custom_fields(
        {
            "Job Applicant": [
                {
                    "fieldname": "average_interview_score",
                    "label": "Average Interview Score",
                    "fieldtype": "Float",
                    "insert_after": "applicant_rating",
                    "read_only": 1,
                    "default": "0",
                },
                {
                    "fieldname": "ai_score",
                    "label": "AI Score",
                    "fieldtype": "Float",
                    "insert_after": "status",
                },
                {
                    "fieldname": "ai_summary",
                    "label": "AI Summary",
                    "fieldtype": "Text",
                    "insert_after": "ai_score",
                },
                {
                    "fieldname": "skills_extracted",
                    "label": "Skills Extracted",
                    "fieldtype": "Table",
                    "options": "Applicant Skill",
                    "insert_after": "ai_summary",
                },
                {
                    "fieldname": "source_channel",
                    "label": "Source Channel",
                    "fieldtype": "Select",
                    "options": "\nLinkedIn\nNaukri\nDirect\nReferral",
                    "insert_after": "skills_extracted",
                },
            ]
        },
        update=True,
    )
