import frappe


def execute(filters=None):
	columns = [
		{"label": "Moulding Entry", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Moulding", "width": 140},
		{"label": "Method", "fieldname": "moulding_method", "fieldtype": "Data", "width": 130},
		{"label": "Work Order", "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 130},
		{"label": "Pattern", "fieldname": "pattern", "fieldtype": "Link", "options": "Foundry Pattern", "width": 130},
		{"label": "Mould Qty", "fieldname": "mould_quantity", "fieldtype": "Int", "width": 100},
		{"label": "QC Status", "fieldname": "qc_status", "fieldtype": "Data", "width": 100},
	]
	data = frappe.get_all(
		"Foundry Moulding",
		fields=["name", "moulding_method", "work_order", "pattern", "mould_quantity", "qc_status"],
		order_by="creation desc",
	)
	return columns, data
