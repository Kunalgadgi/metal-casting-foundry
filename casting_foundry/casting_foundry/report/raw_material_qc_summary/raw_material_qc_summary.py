import frappe


def execute(filters=None):
	columns = [
		{"label": "RM QC", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Raw Material QC", "width": 140},
		{"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 140},
		{"label": "Item", "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 140},
		{"label": "Grade", "fieldname": "grade", "fieldtype": "Data", "width": 100},
		{"label": "Weighed (KG)", "fieldname": "actual_weighed_kg", "fieldtype": "Float", "width": 110},
		{"label": "Approved (KG)", "fieldname": "approved_qty_kg", "fieldtype": "Float", "width": 110},
		{"label": "Rejected (KG)", "fieldname": "rejected_qty_kg", "fieldtype": "Float", "width": 110},
		{"label": "QC Status", "fieldname": "qc_status", "fieldtype": "Data", "width": 100},
	]
	data = frappe.get_all(
		"Foundry Raw Material QC",
		fields=["name", "supplier", "item", "grade", "actual_weighed_kg", "approved_qty_kg", "rejected_qty_kg", "qc_status"],
		order_by="creation desc",
	)
	return columns, data
