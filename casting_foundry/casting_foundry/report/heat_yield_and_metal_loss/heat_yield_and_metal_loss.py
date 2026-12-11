import frappe


def execute(filters=None):
	columns = [
		{"label": "Heat", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Heat", "width": 150},
		{"label": "Date", "fieldname": "heat_date", "fieldtype": "Date", "width": 100},
		{"label": "Furnace", "fieldname": "furnace", "fieldtype": "Data", "width": 110},
		{"label": "Grade", "fieldname": "metal_grade", "fieldtype": "Data", "width": 110},
		{"label": "Actual Charge (KG)", "fieldname": "actual_charge_kg", "fieldtype": "Float", "width": 140},
		{"label": "Molten Metal (KG)", "fieldname": "actual_molten_metal_kg", "fieldtype": "Float", "width": 140},
		{"label": "Slag/Loss (KG)", "fieldname": "slag_spill_loss_kg", "fieldtype": "Float", "width": 130},
		{"label": "Yield %", "fieldname": "metal_yield_pct", "fieldtype": "Percent", "width": 100},
	]
	data = frappe.get_all(
		"Foundry Heat",
		fields=[
			"name",
			"heat_date",
			"furnace",
			"metal_grade",
			"actual_charge_kg",
			"actual_molten_metal_kg",
			"slag_spill_loss_kg",
			"metal_yield_pct",
		],
		order_by="heat_date desc",
	)
	return columns, data
