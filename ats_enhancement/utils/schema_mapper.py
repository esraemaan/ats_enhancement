import frappe

ATS_DOCTYPES = ["Job Opening", "Job Applicant", "Interview", "Job Offer"]


def get_doctype_schema(doctype_name: str) -> dict:
    if not doctype_name or not isinstance(doctype_name, str):
        return {"doctype": doctype_name, "exists": False, "fields": [], "links": [], "child_tables": []}

    if not frappe.db.exists("DocType", doctype_name):
        return {"doctype": doctype_name, "exists": False, "fields": [], "links": [], "child_tables": []}

    meta = frappe.get_meta(doctype_name)
    fields = []
    links = []
    child_tables = []

    for df in meta.fields:
        if df.fieldtype in ("Section Break", "Column Break", "Tab Break", "HTML"):
            continue
        fields.append({
            "fieldname": df.fieldname,
            "label": df.label,
            "fieldtype": df.fieldtype,
            "options": df.options,
            "reqd": bool(df.reqd),
        })
        if df.fieldtype == "Link" and df.options:
            links.append({"fieldname": df.fieldname, "target_doctype": df.options})
        elif df.fieldtype == "Table" and df.options:
            child_tables.append({"fieldname": df.fieldname, "child_doctype": df.options})

    return {
        "doctype": doctype_name,
        "exists": True,
        "fields": fields,
        "links": links,
        "child_tables": child_tables,
    }


def map_all_ats_doctypes() -> dict:
    return {dt: get_doctype_schema(dt) for dt in ATS_DOCTYPES}
