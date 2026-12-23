frappe.listview_settings["Job Applicant"] = {
    onload(listview) {
        listview.page.add_inner_button(__("Bulk Import Resumes"), () => {
            new frappe.ui.FileUploader({
                method: "ats_enhancement.api.bulk_import_resumes",
                allow_multiple: true,
                restrictions: {
                    allowed_file_types: [".pdf"]
                },
                on_success(file_doc) {
                    frappe.show_alert({
                        message: __("Resume uploaded & queued for parsing"),
                        indicator: "green"
                    });
                    listview.refresh();
                }
            });
        });
    }
};
