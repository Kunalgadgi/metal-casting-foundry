import frappe


def execute(filters=None):
	columns = [
		{"label": "Operation", "fieldname": "operation", "fieldtype": "Data", "width": 150},
		{"label": "Entries", "fieldname": "entries", "fieldtype": "Int", "width": 90},
		{"label": "Input Qty", "fieldname": "input_qty", "fieldtype": "Int", "width": 100},
		{"label": "Accepted Qty", "fieldname": "accepted_qty", "fieldtype": "Int", "width": 110},
		{"label": "Rejected Qty", "fieldname": "rejected_qty", "fieldtype": "Int", "width": 110},
	]
	data = frappe.db.sql(
		"""
		SELECT operation, COUNT(name) AS entries, SUM(input_qty) AS input_qty,
		       SUM(accepted_qty) AS accepted_qty, SUM(rejected_qty) AS rejected_qty
		FROM `tabFoundry Operation Entry`
		WHERE docstatus = 1
		GROUP BY operation
		""",
		as_dict=True,
	)
	return columns, data
