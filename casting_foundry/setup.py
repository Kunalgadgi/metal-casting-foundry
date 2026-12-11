import frappe

FOUNDRY_ROLES = [
	"Foundry Supervisor",
	"Foundry Melting Operator",
	"Foundry Moulding Operator",
	"Foundry Pouring Operator",
	"Foundry Finishing Worker",
	"Foundry QC Inspector",
	"Foundry Labour Supervisor",
	"Foundry Store Manager",
]


def setup_foundry_defaults():
	"""Idempotently ensure Foundry Roles, Workflow States, and configurable Workflows exist."""
	for role_name in FOUNDRY_ROLES:
		if not frappe.db.exists("Role", role_name):
			frappe.get_doc({"doctype": "Role", "role_name": role_name, "desk_access": 1}).insert(
				ignore_permissions=True
			)

	for state, style in [
		("Pending", "Warning"),
		("Approved", "Success"),
		("Rejected", "Danger"),
		("Closed", "Primary"),
	]:
		if not frappe.db.exists("Workflow State", state):
			frappe.get_doc(
				{"doctype": "Workflow State", "workflow_state_name": state, "style": style}
			).insert(ignore_permissions=True)

	for action in ("Approve", "Reject"):
		if not frappe.db.exists("Workflow Action Master", action):
			frappe.get_doc({"doctype": "Workflow Action Master", "workflow_action_name": action}).insert(
				ignore_permissions=True
			)

	if not frappe.db.exists("Workflow", "Foundry Pattern Request Approval"):
		wf = frappe.get_doc(
			{
				"doctype": "Workflow",
				"workflow_name": "Foundry Pattern Request Approval",
				"document_type": "Foundry Pattern Request",
				"is_active": 1,
				"workflow_state_field": "workflow_state",
				"states": [
					{"state": "Pending", "doc_status": "0", "allow_edit": "Foundry Supervisor"},
					{"state": "Approved", "doc_status": "1", "allow_edit": "Foundry QC Inspector"},
					{"state": "Rejected", "doc_status": "0", "allow_edit": "Foundry QC Inspector"},
				],
				"transitions": [
					{
						"state": "Pending",
						"action": "Approve",
						"next_state": "Approved",
						"allowed": "Foundry QC Inspector",
					},
					{
						"state": "Pending",
						"action": "Reject",
						"next_state": "Rejected",
						"allowed": "Foundry QC Inspector",
					},
				],
			}
		)
		wf.insert(ignore_permissions=True)
