import frappe


def execute(filters=None):
	columns = [
		{"label": "Final QC", "fieldname": "name", "fieldtype": "Link", "options": "Foundry Final QC", "width": 130},
		{"label": "Work Order", "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 130},
		{"label": "Casting Lot", "fieldname": "casting_lot", "fieldtype": "Link", "options": "Foundry Shakeout Lot", "width": 130},
		{"label": "Approved Qty", "fieldname": "approved_qty", "fieldtype": "Int", "width": 110},
		{"label": "Ready for Packing", "fieldname": "ready_for_packing", "fieldtype": "Check", "width": 130},
	]
	data = frappe.get_all(
		"Foundry Final QC",
		filters={"docstatus": 1, "ready_for_packing": 1},
		fields=["name", "work_order", "casting_lot", "approved_qty", "ready_for_packing"],
		order_by="creation desc",
	)
	return columns, data
