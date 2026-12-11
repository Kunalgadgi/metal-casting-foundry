import frappe


def execute(filters=None):
	columns = [
		{"label": "Shakeout Lot", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Shakeout Lot", "width": 150},
		{"label": "Heat", "fieldname": "heat", "fieldtype": "Link", "options": "Foundry Heat", "width": 130},
		{"label": "Work Order", "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 130},
		{"label": "Reclaimed Sand (KG)", "fieldname": "reclaimed_sand_kg", "fieldtype": "Float", "width": 150},
	]
	data = frappe.get_all(
		"Foundry Shakeout Lot",
		fields=["name", "heat", "work_order", "reclaimed_sand_kg"],
		order_by="creation desc",
	)
	return columns, data
