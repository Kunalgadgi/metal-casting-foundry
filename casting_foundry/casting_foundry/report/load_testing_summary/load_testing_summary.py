import frappe


def execute(filters=None):
	columns = [
		{"label": "Load Test", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Load Test", "width": 130},
		{"label": "Work Order", "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 130},
		{"label": "Casting Lot", "fieldname": "casting_lot", "fieldtype": "Link", "options": "Foundry Shakeout Lot", "width": 130},
		{"label": "Load (kN)", "fieldname": "actual_load_kn", "fieldtype": "Float", "width": 100},
		{"label": "Hold (s)", "fieldname": "actual_hold_seconds", "fieldtype": "Int", "width": 90},
		{"label": "Deflection (mm)", "fieldname": "deflection_mm", "fieldtype": "Float", "width": 120},
		{"label": "Result", "fieldname": "result", "fieldtype": "Data", "width": 100},
	]
	data = frappe.get_all(
		"Foundry Load Test",
		fields=["name", "work_order", "casting_lot", "actual_load_kn", "actual_hold_seconds", "deflection_mm", "result"],
		order_by="creation desc",
	)
	return columns, data
