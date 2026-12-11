import frappe


def execute(filters=None):
	columns = [
		{"label": "Work Order", "fieldname": "name", "fieldtype": "Link", "options": "Work Order", "width": 140},
		{"label": "Item", "fieldname": "production_item", "fieldtype": "Link", "options": "Item", "width": 140},
		{"label": "Sales Order", "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 140},
		{"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 90},
		{"label": "Produced Qty", "fieldname": "produced_qty", "fieldtype": "Float", "width": 110},
		{"label": "Labour Cost", "fieldname": "labour_cost", "fieldtype": "Currency", "width": 120},
	]
	wos = frappe.get_all(
		"Work Order",
		fields=["name", "production_item", "sales_order", "qty", "produced_qty"],
		order_by="creation desc",
	)
	for wo in wos:
		wo["labour_cost"] = frappe.db.sql(
			"SELECT COALESCE(SUM(total_amount), 0) FROM `tabFoundry Labour Entry` WHERE work_order = %s AND docstatus = 1",
			(wo["name"],),
		)[0][0]
	return columns, wos
