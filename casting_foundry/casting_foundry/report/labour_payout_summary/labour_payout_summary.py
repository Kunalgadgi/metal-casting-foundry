import frappe


def execute(filters=None):
	columns = [
		{"label": "Employee", "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 160},
		{"label": "Rate Basis", "fieldname": "rate_basis", "fieldtype": "Data", "width": 130},
		{"label": "Paid", "fieldname": "paid", "fieldtype": "Check", "width": 70},
		{"label": "Total Amount", "fieldname": "total_amount", "fieldtype": "Currency", "width": 130},
	]
	data = frappe.db.sql(
		"""
		SELECT employee, rate_basis, paid, SUM(total_amount) AS total_amount
		FROM `tabFoundry Labour Entry`
		WHERE docstatus = 1
		GROUP BY employee, rate_basis, paid
		ORDER BY total_amount DESC
		""",
		as_dict=True,
	)
	return columns, data
