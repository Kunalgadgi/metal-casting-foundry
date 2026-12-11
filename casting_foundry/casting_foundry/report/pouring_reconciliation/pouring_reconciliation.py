import frappe


def execute(filters=None):
	columns = [
		{"label": "Pouring Entry", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Pouring Entry", "width": 140},
		{"label": "Heat", "fieldname": "heat", "fieldtype": "Link", "options": "Foundry Heat", "width": 130},
		{"label": "Work Order", "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 130},
		{"label": "Method", "fieldname": "moulding_method", "fieldtype": "Data", "width": 130},
		{"label": "Moulds Poured", "fieldname": "moulds_poured", "fieldtype": "Int", "width": 110},
		{"label": "Pour Weight (KG)", "fieldname": "pour_weight_kg", "fieldtype": "Float", "width": 130},
		{"label": "Poured Pieces", "fieldname": "poured_pieces", "fieldtype": "Int", "width": 110},
		{"label": "QC Result", "fieldname": "pouring_qc_result", "fieldtype": "Data", "width": 100},
	]
	data = frappe.get_all(
		"Foundry Pouring Entry",
		fields=[
			"name",
			"heat",
			"work_order",
			"moulding_method",
			"moulds_poured",
			"pour_weight_kg",
			"poured_pieces",
			"pouring_qc_result",
		],
		order_by="creation desc",
	)
	return columns, data
