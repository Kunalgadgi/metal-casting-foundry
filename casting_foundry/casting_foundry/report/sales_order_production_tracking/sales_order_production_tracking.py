import frappe


def execute(filters=None):
	columns = [
		{"label": "Sales Order", "fieldname": "name", "fieldtype": "Link", "options": "Sales Order", "width": 140},
		{"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 150},
		{"label": "Order Date", "fieldname": "transaction_date", "fieldtype": "Date", "width": 100},
		{"label": "Delivery Date", "fieldname": "delivery_date", "fieldtype": "Date", "width": 100},
		{"label": "Structure", "fieldname": "foundry_order_structure", "fieldtype": "Data", "width": 120},
		{"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 120},
		{"label": "Grand Total", "fieldname": "grand_total", "fieldtype": "Currency", "width": 130},
	]
	data = frappe.get_all(
		"Sales Order",
		filters={"docstatus": 1},
		fields=["name", "customer", "transaction_date", "delivery_date", "foundry_order_structure", "status", "grand_total"],
		order_by="transaction_date desc",
	)
	return columns, data
