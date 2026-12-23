app_name = "ats_enhancement"
app_title = "Ats Enhancement"
app_publisher = "Hajira Anjum"
app_description = "Custom ATS enhancements for HRMS"
app_email = "hajiraanjum1001@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "ats_enhancement",
# 		"logo": "/assets/ats_enhancement/logo.png",
# 		"title": "Ats Enhancement",
# 		"route": "/ats_enhancement",
# 		"has_permission": "ats_enhancement.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/ats_enhancement/css/ats_enhancement.css"
# app_include_js = "/assets/ats_enhancement/js/ats_enhancement.js"

# include js, css files in header of web template
# web_include_css = "/assets/ats_enhancement/css/ats_enhancement.css"
# web_include_js = "/assets/ats_enhancement/js/ats_enhancement.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "ats_enhancement/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "ats_enhancement/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "ats_enhancement.utils.jinja_methods",
# 	"filters": "ats_enhancement.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "ats_enhancement.install.before_install"
# after_install = "ats_enhancement.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "ats_enhancement.uninstall.before_uninstall"
# after_uninstall = "ats_enhancement.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "ats_enhancement.utils.before_app_install"
# after_app_install = "ats_enhancement.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "ats_enhancement.utils.before_app_uninstall"
# after_app_uninstall = "ats_enhancement.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "ats_enhancement.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "ats_enhancement.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "ats_enhancement.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["ats_enhancement.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"ats_enhancement.tasks.all"
# 	],
# 	"daily": [
# 		"ats_enhancement.tasks.daily"
# 	],
# 	"hourly": [
# 		"ats_enhancement.tasks.hourly"
# 	],
# 	"weekly": [
# 		"ats_enhancement.tasks.weekly"
# 	],
# 	"monthly": [
# 		"ats_enhancement.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "ats_enhancement.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "ats_enhancement.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "ats_enhancement.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["ats_enhancement.utils.before_request"]
# after_request = ["ats_enhancement.utils.after_request"]

# Job Events
# ----------
# before_job = ["ats_enhancement.utils.before_job"]
# after_job = ["ats_enhancement.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"ats_enhancement.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


after_migrate = ["ats_enhancement.setup.after_migrate"]

fixtures = [
    {
        "dt": "Custom Field",
        "filters": [
            ["dt", "=", "Job Applicant"],
            ["fieldname", "in", ["ai_score", "ai_summary", "skills_extracted", "source_channel", "average_interview_score"]],
        ],
    }
]

doc_events = {
    "Job Applicant": {
        "before_save": "ats_enhancement.job_applicant.job_applicant.auto_reject_if_low",
        "after_insert": "ats_enhancement.job_applicant.job_applicant.after_insert",
        "on_update": "ats_enhancement.job_applicant.job_applicant.on_update",
    }
}

doctype_list_js = {
    "Job Applicant": "public/js/job_applicant_list.js"
}
