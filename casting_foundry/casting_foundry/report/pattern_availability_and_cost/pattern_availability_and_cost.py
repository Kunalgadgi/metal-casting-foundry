import frappe


def execute(filters=None):
	columns = [
		{"label": "Pattern", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Pattern", "width": 150},
		{"label": "Item", "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 140},
		{"label": "Marking", "fieldname": "marking", "fieldtype": "Data", "width": 100},
		{"label": "Ownership", "fieldname": "ownership", "fieldtype": "Data", "width": 100},
		{"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 110},
		{"label": "Condition", "fieldname": "condition", "fieldtype": "Data", "width": 110},
		{"label": "Usage Count", "fieldname": "usage_count", "fieldtype": "Int", "width": 110},
		{"label": "Max Life", "fieldname": "max_life_pours", "fieldtype": "Int", "width": 100},
		{"label": "Reserved SO", "fieldname": "reserved_sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 140},
		{"label": "Mfg Cost", "fieldname": "manufacturing_cost", "fieldtype": "Currency", "width": 120},
	]
	data = frappe.get_all(
		"Foundry Pattern",
		fields=[
			"name",
			"item",
			"marking",
			"ownership",
			"status",
			"condition",
			"usage_count",
			"max_life_pours",
			"reserved_sales_order",
			"manufacturing_cost",
		],
		order_by="modified desc",
	)
	return columns, data
