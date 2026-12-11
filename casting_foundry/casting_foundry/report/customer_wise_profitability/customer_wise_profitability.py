import frappe


def execute(filters=None):
	columns = [
		{"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 180},
		{"label": "Total Billed", "fieldname": "total_billed", "fieldtype": "Currency", "width": 140},
		{"label": "Invoices", "fieldname": "invoice_count", "fieldtype": "Int", "width": 100},
	]
	data = frappe.db.sql(
		"""
		SELECT customer, SUM(grand_total) AS total_billed, COUNT(name) AS invoice_count
		FROM `tabSales Invoice`
		WHERE docstatus = 1
		GROUP BY customer
		ORDER BY total_billed DESC
		""",
		as_dict=True,
	)
	return columns, data
