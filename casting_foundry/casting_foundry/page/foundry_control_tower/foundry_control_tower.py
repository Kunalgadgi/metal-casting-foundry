import frappe


@frappe.whitelist()
def get_control_tower_data(sales_order=None):
	so_filter = {"sales_order": sales_order} if sales_order else {}

	work_orders = []
	if sales_order:
		work_orders = frappe.get_all("Work Order", filters={"sales_order": sales_order}, pluck="name")

	wo_filter = {"work_order": ["in", work_orders]} if (sales_order and work_orders) else ({"work_order": "__none__"} if sales_order else {})

	lots = frappe.get_all("Foundry Shakeout Lot", filters=so_filter, pluck="name") if sales_order else []
	lot_filter = {"casting_lot": ["in", lots]} if (sales_order and lots) else ({"casting_lot": "__none__"} if sales_order else {})

	heats = frappe.get_all("Foundry Shakeout Lot", filters=so_filter, pluck="heat") if sales_order else []
	heat_filter = {"name": ["in", heats]} if (sales_order and heats) else ({"name": "__none__"} if sales_order else {})

	active_heats = frappe.db.count(
		"Foundry Heat",
		{**heat_filter, "status": ["in", ["Open", "Melting", "QC Pending", "Approved", "Pouring"]]},
	)
	pending_rm_qc = frappe.db.count("Foundry Raw Material QC", {"qc_status": "Pending"})
	pending_test_bars = frappe.db.count("Foundry Test Bar QC", {"result": "Pending"})
	running_work_orders = frappe.db.count(
		"Work Order",
		{**({"sales_order": sales_order} if sales_order else {}), "status": ["in", ["Not Started", "In Process", "Completed"]]},
	)
	pouring_entries = frappe.db.count("Foundry Pouring Entry", {**wo_filter, "docstatus": 1})
	casting_lots = frappe.db.count("Foundry Shakeout Lot", {**so_filter, "docstatus": 1})
	final_qc_ready = frappe.db.count("Foundry Final QC", {**lot_filter, "ready_for_packing": 1, "docstatus": 1})
	packed_entries = frappe.db.count("Foundry Packing Entry", {**so_filter, "docstatus": 1})

	# Step-wise summary for the selected Sales Order (or overall)
	ordered_qty = 0
	if sales_order:
		ordered_qty = frappe.db.sql(
			"SELECT COALESCE(SUM(qty), 0) FROM `tabSales Order Item` WHERE parent=%s", (sales_order,)
		)[0][0]

	good_shakeout = frappe.db.sql(
		f"SELECT COALESCE(SUM(good_castings), 0), COALESCE(SUM(rejected_castings), 0) FROM `tabFoundry Shakeout Lot` WHERE docstatus=1 {'AND sales_order=%s' if sales_order else ''}",
		((sales_order,) if sales_order else ()),
	)[0]

	rejected_ops = frappe.db.sql(
		f"SELECT COALESCE(SUM(rejected_qty), 0) FROM `tabFoundry Operation Entry` WHERE docstatus=1 {'AND sales_order=%s' if sales_order else ''}",
		((sales_order,) if sales_order else ()),
	)[0][0]

	final_totals = frappe.db.sql(
		f"SELECT COALESCE(SUM(approved_qty), 0), COALESCE(SUM(rejected_qty), 0) FROM `tabFoundry Final QC` WHERE docstatus=1 {'AND casting_lot IN (%s)' % ','.join(['%s']*len(lots)) if (sales_order and lots) else ('AND 1=0' if sales_order else '')}",
		(tuple(lots) if (sales_order and lots) else ()),
	)[0]

	labour_total = frappe.db.sql(
		f"SELECT COALESCE(SUM(total_amount), 0) FROM `tabFoundry Labour Entry` WHERE docstatus=1 {'AND work_order IN (%s)' % ','.join(['%s']*len(work_orders)) if (sales_order and work_orders) else ('AND 1=0' if sales_order else '')}",
		(tuple(work_orders) if (sales_order and work_orders) else ()),
	)[0][0]

	sales_orders = frappe.get_all(
		"Sales Order",
		filters={"docstatus": ["in", [0, 1]]},
		fields=["name", "customer", "status"],
		order_by="modified desc",
		limit=25,
	)

	steps = [
		{"step": 1, "key": "order", "title": "1. Order & Pattern", "zone": "rm", "done": bool(sales_order or running_work_orders), "detail": f"Ordered: {int(ordered_qty or 0)} PCS"},
		{"step": 2, "key": "rm_sand", "title": "2. RM & Sand QC", "zone": "sand", "done": frappe.db.count("Foundry Sand Batch", {"qc_status": "Approved", "docstatus": 1}) > 0, "detail": f"Pending RM QC: {pending_rm_qc}"},
		{"step": 3, "key": "melting", "title": "3. Melting & Test Bar", "zone": "furnace", "done": (len(heats) > 0 if sales_order else frappe.db.count("Foundry Heat", {"docstatus": 1}) > 0), "detail": f"Active Heats: {active_heats}"},
		{"step": 4, "key": "pouring", "title": "4. Moulding & Pouring", "zone": "pouring", "done": pouring_entries > 0, "detail": f"Pours: {pouring_entries}"},
		{"step": 5, "key": "shakeout", "title": "5. Shakeout & Lot", "zone": "shakeout", "done": casting_lots > 0, "detail": f"Good: {int(good_shakeout[0] or 0)} | Rej: {int(good_shakeout[1] or 0)}"},
		{"step": 6, "key": "finishing", "title": "6. Finishing & Labour", "zone": "finishing", "done": float(labour_total or 0) > 0, "detail": f"Op Rej: {int(rejected_ops or 0)} | ₹{int(labour_total or 0)}"},
		{"step": 7, "key": "final_qc", "title": "7. Load & Final QC", "zone": "qc", "done": final_qc_ready > 0, "detail": f"Good: {int(final_totals[0] or 0)} | Rej: {int(final_totals[1] or 0)}"},
		{"step": 8, "key": "packing", "title": "8. Packing & Dispatch", "zone": "packing", "done": packed_entries > 0, "detail": f"Packed Lots: {packed_entries}"},
	]

	return {
		"active_heats": active_heats,
		"pending_rm_qc": pending_rm_qc,
		"pending_test_bars": pending_test_bars,
		"running_work_orders": running_work_orders,
		"pouring_entries": pouring_entries,
		"casting_lots": casting_lots,
		"final_qc_ready": final_qc_ready,
		"packed_entries": packed_entries,
		"sales_orders": sales_orders,
		"steps": steps,
	}
