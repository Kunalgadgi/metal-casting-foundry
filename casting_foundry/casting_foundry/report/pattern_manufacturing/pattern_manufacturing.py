import frappe


def execute(filters=None):
	columns = [
		{"label": "Pattern Request", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Pattern Request", "width": 140},
		{"label": "Sales Order", "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 130},
		{"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 140},
		{"label": "Item", "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 130},
		{"label": "Marking", "fieldname": "marking", "fieldtype": "Data", "width": 100},
		{"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 110},
		{"label": "Mfg Cost", "fieldname": "manufacturing_cost", "fieldtype": "Currency", "width": 120},
		{"label": "Billed", "fieldname": "billed_in_sales_invoice", "fieldtype": "Check", "width": 80},
	]
	data = frappe.get_all(
		"Foundry Pattern Request",
		fields=["name", "sales_order", "customer", "item", "marking", "status", "manufacturing_cost", "billed_in_sales_invoice"],
		order_by="creation desc",
	)
	return columns, data
