import frappe


def execute(filters=None):
	columns = [
		{"label": "Sand Batch", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Sand Batch", "width": 140},
		{"label": "Date", "fieldname": "batch_date", "fieldtype": "Date", "width": 100},
		{"label": "Sand Type", "fieldname": "sand_type", "fieldtype": "Data", "width": 110},
		{"label": "New Sand (KG)", "fieldname": "new_sand_kg", "fieldtype": "Float", "width": 120},
		{"label": "Reclaimed Sand (KG)", "fieldname": "reclaimed_sand_kg", "fieldtype": "Float", "width": 140},
		{"label": "Additives (KG)", "fieldname": "additives_kg", "fieldtype": "Float", "width": 120},
		{"label": "Total Sand (KG)", "fieldname": "total_prepared_sand_kg", "fieldtype": "Float", "width": 130},
		{"label": "QC Status", "fieldname": "qc_status", "fieldtype": "Data", "width": 100},
	]
	data = frappe.get_all(
		"Foundry Sand Batch",
		fields=[
			"name",
			"batch_date",
			"sand_type",
			"new_sand_kg",
			"reclaimed_sand_kg",
			"additives_kg",
			"total_prepared_sand_kg",
			"qc_status",
		],
		order_by="batch_date desc",
	)
	return columns, data
