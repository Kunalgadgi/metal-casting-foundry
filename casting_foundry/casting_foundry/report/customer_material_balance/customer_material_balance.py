import frappe


def execute(filters=None):
	columns = [
		{"label": "Doc", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Customer Material", "width": 130},
		{"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 140},
		{"label": "Item", "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 130},
		{"label": "Grade", "fieldname": "grade", "fieldtype": "Data", "width": 90},
		{"label": "Accepted (KG)", "fieldname": "accepted_weight_kg", "fieldtype": "Float", "width": 110},
		{"label": "Consumed (KG)", "fieldname": "consumed_weight_kg", "fieldtype": "Float", "width": 110},
		{"label": "Returned/Scrap (KG)", "fieldname": "returned_scrap_kg", "fieldtype": "Float", "width": 130},
		{"label": "Balance (KG)", "fieldname": "remaining_balance_kg", "fieldtype": "Float", "width": 110},
	]
	data = frappe.get_all(
		"Foundry Customer Material",
		fields=["name", "customer", "item", "grade", "accepted_weight_kg", "consumed_weight_kg", "returned_scrap_kg", "remaining_balance_kg"],
		order_by="creation desc",
	)
	return columns, data
