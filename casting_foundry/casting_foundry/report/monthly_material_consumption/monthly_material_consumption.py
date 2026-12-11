import frappe


def execute(filters=None):
	columns = [
		{"label": "Month", "fieldname": "month", "fieldtype": "Data", "width": 100},
		{"label": "Item", "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 160},
		{"label": "Actual Consumed (KG)", "fieldname": "consumed_kg", "fieldtype": "Float", "width": 150},
	]
	data = frappe.db.sql(
		"""
		SELECT DATE_FORMAT(h.heat_date, '%%Y-%%m') AS month, c.item, SUM(c.actual_weighed_kg) AS consumed_kg
		FROM `tabFoundry Charge Allocation` c
		JOIN `tabFoundry Heat` h ON c.parent = h.name
		WHERE h.docstatus = 1
		GROUP BY month, c.item
		ORDER BY month DESC, consumed_kg DESC
		""",
		as_dict=True,
	)
	return columns, data
