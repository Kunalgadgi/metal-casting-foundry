import frappe


def execute(filters=None):
	columns = [
		{"label": "Labour Entry", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Labour Entry", "width": 140},
		{"label": "Employee", "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 150},
		{"label": "Casting Lot", "fieldname": "casting_lot", "fieldtype": "Link", "options": "Foundry Shakeout Lot", "width": 140},
		{"label": "Rate Basis", "fieldname": "rate_basis", "fieldtype": "Data", "width": 130},
		{"label": "Accepted PCS", "fieldname": "accepted_pcs", "fieldtype": "Int", "width": 110},
		{"label": "Hours", "fieldname": "hours", "fieldtype": "Float", "width": 90},
		{"label": "Weight (KG)", "fieldname": "weight_kg", "fieldtype": "Float", "width": 110},
		{"label": "Total Amount", "fieldname": "total_amount", "fieldtype": "Currency", "width": 130},
	]
	data = frappe.get_all(
		"Foundry Labour Entry",
		fields=["name", "employee", "casting_lot", "rate_basis", "accepted_pcs", "hours", "weight_kg", "total_amount"],
		order_by="creation desc",
	)
	return columns, data
