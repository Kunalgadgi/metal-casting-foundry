import frappe


def execute(filters=None):
	columns = [
		{"label": "Marking", "fieldname": "foundry_marking", "fieldtype": "Data", "width": 130},
		{"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
		{"label": "Ordered Qty", "fieldname": "qty", "fieldtype": "Float", "width": 110},
		{"label": "Order Value", "fieldname": "amount", "fieldtype": "Currency", "width": 130},
	]
	data = frappe.db.sql(
		"""
		SELECT COALESCE(soi.foundry_marking, 'Unmarked') AS foundry_marking, soi.item_code,
		       SUM(soi.qty) AS qty, SUM(soi.amount) AS amount
		FROM `tabSales Order Item` soi
		JOIN `tabSales Order` so ON soi.parent = so.name
		WHERE so.docstatus = 1
		GROUP BY foundry_marking, soi.item_code
		ORDER BY amount DESC
		""",
		as_dict=True,
	)
	return columns, data
