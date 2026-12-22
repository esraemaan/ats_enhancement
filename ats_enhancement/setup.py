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
                }
            ]
        },
        update=True,
    )
