import frappe


def execute(filters=None):
	columns = [
		{"label": "Shakeout Lot", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Shakeout Lot", "width": 140},
		{"label": "Lot Number", "fieldname": "casting_lot_number", "fieldtype": "Data", "width": 150},
		{"label": "Heat", "fieldname": "heat", "fieldtype": "Link", "options": "Foundry Heat", "width": 130},
		{"label": "Rejected PCS", "fieldname": "rejected_castings", "fieldtype": "Int", "width": 110},
		{"label": "Runner & Riser (KG)", "fieldname": "runner_riser_kg", "fieldtype": "Float", "width": 140},
		{"label": "Disposition", "fieldname": "rejected_disposition", "fieldtype": "Data", "width": 120},
	]
	data = frappe.get_all(
		"Foundry Shakeout Lot",
		fields=["name", "casting_lot_number", "heat", "rejected_castings", "runner_riser_kg", "rejected_disposition"],
		order_by="creation desc",
	)
	return columns, data
