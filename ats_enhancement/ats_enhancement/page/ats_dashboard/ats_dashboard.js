frappe.pages["ats-dashboard"].on_page_load = function (wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: __("ATS Scoring Dashboard"),
        single_column: true,
    });

    page.set_primary_action(__("Refresh"), () => load_dashboard(page), "refresh");
    load_dashboard(page);
};

function load_dashboard(page) {
    $(page.body).html(`<div class="text-muted p-4">${__("Loading top applicants...")}</div>`);

    frappe.call({
        method: "ats_enhancement.ats_enhancement.page.ats_dashboard.ats_dashboard.get_dashboard_data",
        callback(r) {
            const openings = r.message || [];
            if (!openings.length) {
                $(page.body).html(`<div class="p-4 text-muted">${__("No active Job Openings found.")}</div>`);
                return;
            }

            const sections = openings.map((jo) => {
                const rows = (jo.top_applicants || []).map((app, idx) => `
                    <tr>
                        <td>${idx + 1}</td>
                        <td><a href="/app/job-applicant/${encodeURIComponent(app.name)}">${frappe.utils.escape_html(app.applicant_name || app.name)}</a></td>
                        <td><strong>${flt(app.ai_score, 1)}</strong></td>
                        <td>${flt(app.average_interview_score, 1)}</td>
                        <td><span class="indicator-pill blue">${frappe.utils.escape_html(app.status || "Open")}</span></td>
                        <td>${frappe.utils.escape_html(app.source_channel || "-")}</td>
                    </tr>
                `).join("");

                const tableHtml = rows
                    ? `<table class="table table-bordered table-hover mt-2">
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>${__("Applicant")}</th>
                                <th>${__("AI Score")}</th>
                                <th>${__("Interview Avg")}</th>
                                <th>${__("Status")}</th>
                                <th>${__("Source")}</th>
                            </tr>
                        </thead>
                        <tbody>${rows}</tbody>
                       </table>`
                    : `<p class="text-muted mt-2">${__("No applicants yet for this opening.")}</p>`;

                return `
                    <div class="frappe-card p-3 mb-4">
                        <div class="d-flex justify-content-between align-items-center">
                            <h5 class="mb-0">
                                <a href="/app/job-opening/${encodeURIComponent(jo.name)}">${frappe.utils.escape_html(jo.job_title || jo.name)}</a>
                            </h5>
                            <span class="text-muted small">${frappe.utils.escape_html(jo.department || "")}</span>
                        </div>
                        ${tableHtml}
                    </div>
                `;
            }).join("");

            $(page.body).html(`<div class="p-3">${sections}</div>`);
        },
    });
}
