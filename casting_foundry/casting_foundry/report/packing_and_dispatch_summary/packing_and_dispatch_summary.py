import frappe


def execute(filters=None):
	columns = [
		{"label": "Packing Entry", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Packing Entry", "width": 140},
		{"label": "Sales Order", "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 130},
		{"label": "Casting Lot", "fieldname": "casting_lot", "fieldtype": "Link", "options": "Foundry Shakeout Lot", "width": 130},
		{"label": "Item", "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 130},
		{"label": "Quantity", "fieldname": "quantity", "fieldtype": "Int", "width": 90},
		{"label": "Package No", "fieldname": "package_number", "fieldtype": "Data", "width": 120},
		{"label": "Weight (KG)", "fieldname": "package_weight_kg", "fieldtype": "Float", "width": 110},
	]
	data = frappe.get_all(
		"Foundry Packing Entry",
		fields=["name", "sales_order", "casting_lot", "item", "quantity", "package_number", "package_weight_kg"],
		order_by="creation desc",
	)
	return columns, data
