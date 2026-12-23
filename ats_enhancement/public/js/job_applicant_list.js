frappe.listview_settings["Job Applicant"] = {
    onload(listview) {
        listview.page.add_inner_button(__("Bulk Import Resumes"), () => {
            new frappe.ui.FileUploader({
                method: "ats_enhancement.api.bulk_import_resumes",
                allow_multiple: true,
                restrictions: {
                    allowed_file_types: [".pdf"]
                },
                on_success() {
                    frappe.show_alert({
                        message: __("Resume uploaded & queued for parsing"),
                        indicator: "green"
                    });
                    listview.refresh();
                }
            });
        });

        listview.page.add_inner_button(__("Export Shortlisted CSV"), () => {
            frappe.call({
                method: "ats_enhancement.api.export_shortlisted",
                callback(r) {
                    const csvContent = r.message || "";
                    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
                    const url = URL.createObjectURL(blob);
                    const link = document.createElement("a");
                    link.href = url;
                    link.download = "shortlisted_candidates.csv";
                    document.body.appendChild(link);
                    link.click();
                    document.body.removeChild(link);
                    URL.revokeObjectURL(url);
                    frappe.show_alert({
                        message: __("Shortlisted candidates CSV downloaded"),
                        indicator: "green"
                    });
                }
            });
        });
    }
};
