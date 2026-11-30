app_name = "verisoft_hr"
app_title = "Verisoft HR"
app_publisher = "Verisoft s.r.o."
app_description = "Verisoft HR customizations"
app_email = "info@verisoft.cz"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "verisoft_hr",
# 		"logo": "/assets/verisoft_hr/logo.png",
# 		"title": "Verisoft HR",
# 		"route": "/verisoft_hr",
# 		"has_permission": "verisoft_hr.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `verisoft_hr/dock/verisoft_hr/verisoft_hr.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/verisoft_hr/css/verisoft_hr.css"
# app_include_js = "/assets/verisoft_hr/js/verisoft_hr.js"

# include js, css files in header of web template
# web_include_css = "/assets/verisoft_hr/css/verisoft_hr.css"
# web_include_js = "/assets/verisoft_hr/js/verisoft_hr.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "verisoft_hr/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_js = {"Employee": "public/js/employee_bank_access.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "verisoft_hr/public/icons.svg"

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

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "verisoft_hr.utils.jinja_methods",
# 	"filters": "verisoft_hr.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "verisoft_hr.install.before_install"
# after_install = "verisoft_hr.install.after_install"
after_install = "verisoft_hr.employee_bank_access.setup_bank_access"
after_migrate = "verisoft_hr.employee_bank_access.setup_bank_access"

# Uninstallation
# ------------

# before_uninstall = "verisoft_hr.uninstall.before_uninstall"
# after_uninstall = "verisoft_hr.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "verisoft_hr.utils.before_app_install"
# after_app_install = "verisoft_hr.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "verisoft_hr.utils.before_app_uninstall"
# after_app_uninstall = "verisoft_hr.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "verisoft_hr.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "verisoft_hr.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["verisoft_hr.search.awesomebar_results"]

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

scheduler_events = {
    "cron": {
        "0 7 * * *": ["verisoft_hr.celebration_digest.queue_daily_digest"],
    }
}

# scheduler_events = {
# 	"all": [
# 		"verisoft_hr.tasks.all"
# 	],
# 	"daily": [
# 		"verisoft_hr.tasks.daily"
# 	],
# 	"hourly": [
# 		"verisoft_hr.tasks.hourly"
# 	],
# 	"weekly": [
# 		"verisoft_hr.tasks.weekly"
# 	],
# 	"monthly": [
# 		"verisoft_hr.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "verisoft_hr.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "verisoft_hr.custom.task.CustomTaskMixin"
# }
extend_doctype_class = {
    "Employee": ["verisoft_hr.employee_bank_access.EmployeeBankAccessMixin"],
}

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "verisoft_hr.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "verisoft_hr.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["verisoft_hr.utils.before_request"]
# after_request = ["verisoft_hr.utils.after_request"]

# Job Events
# ----------
# before_job = ["verisoft_hr.utils.before_job"]
# after_job = ["verisoft_hr.utils.after_job"]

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
# 	"verisoft_hr.auth.validate"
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


doc_events = {
    "Bank Details Change Request": {
        "before_insert": "verisoft_hr.profile_access.prevent_native_bank_request",
    },
    "Leave Application": {
        "validate": "verisoft_hr.leave_access.validate_request",
        "before_submit": "verisoft_hr.leave_access.validate_request",
    },
    "Employee Data Change Request": {
        "validate": "verisoft_hr.employee_data_change_request.validate_request",
        "on_update": "verisoft_hr.employee_data_change_request.apply_approved_changes",
    }
}

fixtures = [
    {
        "dt": "Leave Type",
        "filters": [["name", "=", "Nepřítomnost"]],
    },
    {
        "dt": "Property Setter",
        "filters": [["name", "=", "Additional Salary-overwrite_salary_structure_amount-default"]],
    },
    {
        "dt": "Custom Field",
        "filters": [["name", "=", "Employee-custom_reports_to_name"]],
    },
    {
        "dt": "Notification",
        "filters": [["name", "in", [
            "Školení – brzy končí platnost",
            "Školení – platnost skončila",
            "Employee Data Change Request - HR Email",
        ]]],
    },
    {
        "dt": "Report",
        "filters": [["name", "=", "Školení – přehled platnosti"]],
    },
    {
        "dt": "Number Card",
        "filters": [["name", "=", "Company Employees on Leave Today"]],
    },
    {
        "dt": "Workflow",
        "filters": [
            ["name", "in", [
                "Employee Data Change Request Approval",
                "Employee leave request workflow",
            ]]
        ],
    },
    {
        "dt": "Client Script",
        "filters": [
            ["name", "in", [
                "Employee Data Change Request Script",
                "Leave Application - HR Only Leave Types",
            ]]
        ],
    },
    {
        "dt": "Workflow Action Master",
        "filters": [
            ["name", "in", [
                "Submit Request",
                "Submit & Approve",
                "Register",
                "Review",
                "Reject",
                "Approve",
            ]]
        ],
    },
]

override_whitelisted_methods = {
    "hrms.hr.page.employee_profile.employee_profile.request_asset":
        "verisoft_hr.profile_access.request_asset",
    "hrms.hr.page.employee_profile.employee_profile.withdraw_request":
        "verisoft_hr.profile_access.withdraw_request",
    "hrms.hr.page.employee_profile.employee_profile.review_request":
        "verisoft_hr.profile_access.review_request",
    "hrms.hr.page.employee_profile.employee_profile.upload_document":
        "verisoft_hr.profile_access.upload_document",
    "hrms.hr.page.employee_profile.employee_profile.review_document":
        "verisoft_hr.profile_access.review_document",
    "hrms.hr.page.employee_profile.employee_profile.request_document":
        "verisoft_hr.profile_access.request_document",
    "hrms.hr.page.employee_profile.employee_profile.remove_document":
        "verisoft_hr.profile_access.remove_document",
    "hrms.hr.page.employee_profile.employee_profile.get_profile":
        "verisoft_hr.profile_access.get_profile",
    "hrms.hr.page.employee_profile.employee_profile.get_bank_number":
        "verisoft_hr.profile_access.get_bank_number",
    "hrms.hr.page.employee_profile.employee_profile.save_details":
        "verisoft_hr.profile_access.save_details",
    "hrms.hr.page.employee_profile.employee_profile.request_bank_details_change":
        "verisoft_hr.profile_access.use_edcr",
    "hrms.hr.doctype.leave_application.leave_application.get_leave_details":
        "verisoft_hr.leave_access.get_leave_details",
    "hrms.hr.page.organizational_chart.organizational_chart.get_children":
        "verisoft_hr.organizational_chart.get_children",
}
