import frappe
from frappe.model.document import Document

class ATSDashboardConfig(Document):
    def validate(self):
        if self.min_score_threshold is not None and (self.min_score_threshold < 0 or self.min_score_threshold > 100):
            frappe.throw("Min Score Threshold must be between 0 and 100.")
        if self.auto_reject_below is not None and (self.auto_reject_below < 0 or self.auto_reject_below > 100):
            frappe.throw("Auto Reject Below must be between 0 and 100.")
        if (
            self.min_score_threshold is not None
            and self.auto_reject_below is not None
            and self.auto_reject_below > self.min_score_threshold
        ):
            frappe.throw("Auto Reject Below cannot exceed Min Score Threshold.")
