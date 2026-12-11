import frappe


def execute(filters=None):
	columns = [
		{"label": "Mould", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Moulding", "width": 130},
		{"label": "Work Order", "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 130},
		{"label": "Pattern", "fieldname": "pattern", "fieldtype": "Link", "options": "Foundry Pattern", "width": 130},
		{"label": "Sand Batch", "fieldname": "sand_batch", "fieldtype": "Link", "options": "Foundry Sand Batch", "width": 130},
		{"label": "Method", "fieldname": "moulding_method", "fieldtype": "Data", "width": 120},
		{"label": "Mould Qty", "fieldname": "mould_quantity", "fieldtype": "Int", "width": 90},
		{"label": "Inspected", "fieldname": "moulds_inspected", "fieldtype": "Int", "width": 90},
		{"label": "QC Status", "fieldname": "qc_status", "fieldtype": "Data", "width": 100},
	]
	data = frappe.get_all(
		"Foundry Moulding",
		fields=["name", "work_order", "pattern", "sand_batch", "moulding_method", "mould_quantity", "moulds_inspected", "qc_status"],
		order_by="creation desc",
	)
	return columns, data
