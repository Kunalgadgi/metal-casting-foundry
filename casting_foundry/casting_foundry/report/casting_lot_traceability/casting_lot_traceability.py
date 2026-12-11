import frappe


def execute(filters=None):
	columns = [
		{"label": "Shakeout Lot", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Shakeout Lot", "width": 150},
		{"label": "Casting Lot No", "fieldname": "casting_lot_number", "fieldtype": "Data", "width": 160},
		{"label": "Heat", "fieldname": "heat", "fieldtype": "Link", "options": "Foundry Heat", "width": 130},
		{"label": "Work Order", "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 130},
		{"label": "Sales Order", "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 130},
		{"label": "Good PCS", "fieldname": "good_castings", "fieldtype": "Int", "width": 100},
		{"label": "Rejected PCS", "fieldname": "rejected_castings", "fieldtype": "Int", "width": 110},
		{"label": "Reclaimed Sand (KG)", "fieldname": "reclaimed_sand_kg", "fieldtype": "Float", "width": 140},
	]
	data = frappe.get_all(
		"Foundry Shakeout Lot",
		fields=[
			"name",
			"casting_lot_number",
			"heat",
			"work_order",
			"sales_order",
			"good_castings",
			"rejected_castings",
			"reclaimed_sand_kg",
		],
		order_by="creation desc",
	)
	return columns, data
