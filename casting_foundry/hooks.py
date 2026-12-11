app_name = "casting_foundry"
app_title = "Casting Foundry"
app_publisher = "EDCons (MKS) Castings Pvt. Ltd."
app_description = "Smart Foundry ERP for EDCons (MKS) Castings Pvt. Ltd."
app_email = "info@edcons.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
	{
		"name": "casting_foundry",
		"logo": "/assets/casting_foundry/images/foundry-icon.svg",
		"title": "Casting Foundry",
		"route": "/app/edcon-foundry",
	}
]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `casting_foundry/dock/casting_foundry/casting_foundry.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "/assets/casting_foundry/css/casting_foundry.css"
# app_include_js = "/assets/casting_foundry/js/casting_foundry.js"

# include js, css files in header of web template
# web_include_css = "/assets/casting_foundry/css/casting_foundry.css"
# web_include_js = "/assets/casting_foundry/js/casting_foundry.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "casting_foundry/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
	"Sales Invoice": "public/js/sales_invoice.js",
	"Foundry Heat": "public/js/foundry_heat.js",
	"Foundry Shakeout Lot": "public/js/foundry_shakeout_lot.js",
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "casting_foundry/public/icons.svg"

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
# 	"methods": "casting_foundry.utils.jinja_methods",
# 	"filters": "casting_foundry.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "casting_foundry.install.before_install"
after_install = "casting_foundry.setup.setup_foundry_defaults"
after_migrate = "casting_foundry.setup.setup_foundry_defaults"

# Uninstallation
# ------------

# before_uninstall = "casting_foundry.uninstall.before_uninstall"
# after_uninstall = "casting_foundry.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "casting_foundry.utils.before_app_install"
# after_app_install = "casting_foundry.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "casting_foundry.utils.before_app_uninstall"
# after_app_uninstall = "casting_foundry.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "casting_foundry.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "casting_foundry.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "casting_foundry.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["casting_foundry.search.awesomebar_results"]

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

doc_events = {
	"Sales Order": {
		"validate": "casting_foundry.api.foundry_hooks.on_sales_order_validate",
		"on_submit": "casting_foundry.api.foundry_hooks.on_sales_order_submit",
	},
	"Sales Invoice": {
		"on_submit": "casting_foundry.api.foundry_hooks.on_sales_invoice_submit",
	},
	"Foundry Heat": {
		"on_submit": "casting_foundry.api.foundry_hooks.on_heat_submit",
		"on_cancel": "casting_foundry.api.foundry_hooks.on_heat_cancel",
	},
	"Foundry Test Bar QC": {
		"on_submit": "casting_foundry.api.foundry_hooks.publish_tower_update",
	},
	"Foundry Moulding": {
		"on_submit": "casting_foundry.api.foundry_hooks.on_moulding_submit",
	},
	"Foundry Pouring Entry": {
		"on_submit": "casting_foundry.api.foundry_hooks.on_pouring_submit",
	},
	"Foundry Shakeout Lot": {
		"on_submit": "casting_foundry.api.foundry_hooks.publish_tower_update",
	},
	"Foundry Final QC": {
		"on_submit": "casting_foundry.api.foundry_hooks.publish_tower_update",
	},
	"Foundry Packing Entry": {
		"on_submit": "casting_foundry.api.foundry_hooks.publish_tower_update",
	},
}

fixtures = [
	{"dt": "Custom Field", "filters": [["module", "=", "Casting Foundry"]]}
]

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"casting_foundry.tasks.all"
# 	],
# 	"daily": [
# 		"casting_foundry.tasks.daily"
# 	],
# 	"hourly": [
# 		"casting_foundry.tasks.hourly"
# 	],
# 	"weekly": [
# 		"casting_foundry.tasks.weekly"
# 	],
# 	"monthly": [
# 		"casting_foundry.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "casting_foundry.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "casting_foundry.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "casting_foundry.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "casting_foundry.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["casting_foundry.utils.before_request"]
# after_request = ["casting_foundry.utils.after_request"]

# Job Events
# ----------
# before_job = ["casting_foundry.utils.before_job"]
# after_job = ["casting_foundry.utils.after_job"]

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
# 	"casting_foundry.auth.validate"
# ]

# on_social_login = "casting_foundry.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

