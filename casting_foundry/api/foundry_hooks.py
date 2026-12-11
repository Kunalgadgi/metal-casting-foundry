import frappe
from frappe import _


def publish_tower_update(doc, method=None):
	"""Notify connected 3D Control Tower clients on foundry document state changes."""
	frappe.publish_realtime(
		"casting_foundry_update",
		{"doctype": doc.doctype, "name": doc.name},
		after_commit=True,
	)


def on_sales_order_validate(doc, method=None):
	"""Auto-generate Set ID on Set-wise Sales Order rows if missing."""
	if getattr(doc, "foundry_order_structure", None) == "Set-wise":
		default_set = f"SET-{doc.name or frappe.generate_hash(length=6).upper()}"
		for item in doc.get("items") or []:
			if not getattr(item, "foundry_set_id", None):
				item.foundry_set_id = default_set


def on_sales_order_submit(doc, method=None):
	"""Check/reserve Foundry Pattern per Sales Order Item, or auto-create Foundry Pattern Request."""
	for item in doc.get("items") or []:
		pattern_name = getattr(item, "foundry_pattern", None)
		marking = getattr(item, "foundry_marking", None)
		if pattern_name and frappe.db.exists("Foundry Pattern", pattern_name):
			status = frappe.db.get_value("Foundry Pattern", pattern_name, "status")
			if status == "Available":
				frappe.db.set_value(
					"Foundry Pattern",
					pattern_name,
					{"status": "Reserved", "reserved_sales_order": doc.name},
				)
				continue
		existing = frappe.db.exists(
			"Foundry Pattern Request",
			{"sales_order": doc.name, "item": item.item_code, "marking": marking or ""},
		)
		if not existing:
			req = frappe.get_doc(
				{
					"doctype": "Foundry Pattern Request",
					"sales_order": doc.name,
					"customer": doc.customer,
					"item": item.item_code,
					"marking": marking or "",
					"status": "Requested",
				}
			)
			req.insert(ignore_permissions=True)


def on_heat_submit(doc, method=None):
	"""Deduct company-owned RM ONCE via Stock Entry and update customer metal consumption."""
	company_items = []
	for row in doc.get("charge_items") or []:
		if row.customer_material and row.actual_weighed_kg:
			cm = frappe.get_doc("Foundry Customer Material", row.customer_material)
			cm.consumed_weight_kg = (cm.consumed_weight_kg or 0.0) + (row.actual_weighed_kg or 0.0)
			cm.remaining_balance_kg = max(
				0.0,
				(cm.accepted_weight_kg or 0.0) - cm.consumed_weight_kg - (cm.returned_scrap_kg or 0.0),
			)
			cm.db_update()
		elif row.warehouse and row.actual_weighed_kg and not getattr(doc, "consumption_stock_entry", None):
			company_items.append(
				{
					"item_code": row.item,
					"s_warehouse": row.warehouse,
					"qty": row.actual_weighed_kg,
					"batch_no": row.batch_no,
				}
			)

	if company_items and not getattr(doc, "consumption_stock_entry", None):
		company = frappe.db.get_value("Warehouse", company_items[0]["s_warehouse"], "company")
		se = frappe.get_doc(
			{
				"doctype": "Stock Entry",
				"stock_entry_type": "Material Issue",
				"company": company,
				"items": company_items,
				"remarks": _("Authoritative Melting RM Consumption for Heat {0}").format(doc.name),
			}
		)
		se.insert(ignore_permissions=True)
		se.submit()
		doc.db_set("consumption_stock_entry", se.name)

	publish_tower_update(doc, method)


def on_heat_cancel(doc, method=None):
	"""Restore customer metal consumption and cancel single RM Stock Entry on Heat cancel."""
	for row in doc.get("charge_items") or []:
		if row.customer_material and row.actual_weighed_kg:
			cm = frappe.get_doc("Foundry Customer Material", row.customer_material)
			cm.consumed_weight_kg = max(0.0, (cm.consumed_weight_kg or 0.0) - (row.actual_weighed_kg or 0.0))
			cm.remaining_balance_kg = max(
				0.0,
				(cm.accepted_weight_kg or 0.0) - cm.consumed_weight_kg - (cm.returned_scrap_kg or 0.0),
			)
			cm.db_update()

	se_name = getattr(doc, "consumption_stock_entry", None)
	if se_name and frappe.db.exists("Stock Entry", se_name):
		se = frappe.get_doc("Stock Entry", se_name)
		if se.docstatus == 1:
			se.cancel()

	publish_tower_update(doc, method)


def on_sales_invoice_submit(doc, method=None):
	"""Mark recoverable Foundry Pattern Requests linked to the Sales Order as billed (no double billing)."""
	sales_orders = {item.sales_order for item in (doc.get("items") or []) if getattr(item, "sales_order", None)}
	for so in sales_orders:
		reqs = frappe.get_all(
			"Foundry Pattern Request",
			filters={"sales_order": so, "recoverable_from_customer": 1, "billed_in_sales_invoice": 0, "docstatus": 1},
			pluck="name",
		)
		for req in reqs:
			frappe.db.set_value("Foundry Pattern Request", req, "billed_in_sales_invoice", 1)


@frappe.whitelist()
def get_invoice_foundry_adjustments(sales_order):
	"""Return unbilled pattern recovery costs and customer-supplied metal credit for a Sales Order."""
	pattern_cost = frappe.db.sql(
		"""
		SELECT COALESCE(SUM(manufacturing_cost), 0)
		FROM `tabFoundry Pattern Request`
		WHERE sales_order = %s AND recoverable_from_customer = 1 AND billed_in_sales_invoice = 0 AND docstatus = 1
		""",
		(sales_order,),
	)[0][0]
	metal_credit = frappe.db.sql(
		"""
		SELECT COALESCE(SUM(consumed_weight_kg * COALESCE(agreed_rate_per_kg, 0)), 0)
		FROM `tabFoundry Customer Material`
		WHERE sales_order = %s AND docstatus = 1
		""",
		(sales_order,),
	)[0][0]
	return {"pattern_recovery_cost": float(pattern_cost or 0), "customer_metal_credit": float(metal_credit or 0)}


@frappe.whitelist()
def close_heat(heat_name):
	"""Reconcile poured weight and QC completion before closing a Foundry Heat."""
	heat = frappe.get_doc("Foundry Heat", heat_name)
	pending_tb = frappe.db.exists("Foundry Test Bar QC", {"heat": heat_name, "result": "Pending"})
	if pending_tb:
		frappe.throw(_("Cannot close Heat {0}: Test Bar QC {1} is still Pending.").format(heat_name, pending_tb))

	total_poured = frappe.db.sql(
		"SELECT COALESCE(SUM(pour_weight_kg), 0) FROM `tabFoundry Pouring Entry` WHERE heat = %s AND docstatus = 1",
		(heat_name,),
	)[0][0]
	molten = heat.actual_molten_metal_kg or 0.0
	if molten and float(total_poured or 0.0) > molten:
		frappe.throw(
			_("Total poured weight ({0} KG) exceeds Actual Molten Metal ({1} KG).").format(total_poured, molten)
		)

	heat.db_set("status", "Closed")
	publish_tower_update(heat)
	return {"heat": heat_name, "total_poured_kg": float(total_poured or 0.0), "status": "Closed"}


def on_moulding_submit(doc, method=None):
	"""Increment Foundry Pattern usage_count when moulding is submitted."""
	if doc.pattern and frappe.db.exists("Foundry Pattern", doc.pattern):
		current = frappe.db.get_value("Foundry Pattern", doc.pattern, "usage_count") or 0
		frappe.db.set_value("Foundry Pattern", doc.pattern, "usage_count", current + (doc.mould_quantity or 1))
	publish_tower_update(doc, method)


def on_pouring_submit(doc, method=None):
	"""Mark Heat status as Pouring (or QC Pending/Closed) on Pouring Entry submission."""
	if doc.heat and frappe.db.exists("Foundry Heat", doc.heat):
		frappe.db.set_value("Foundry Heat", doc.heat, "status", "Pouring")
	publish_tower_update(doc, method)


@frappe.whitelist()
def get_my_pending_foundry_tasks():
	"""Return pending foundry approvals and tasks across QC, Melting, Moulding, and Labour."""
	return {
		"pending_pattern_requests": frappe.db.count("Foundry Pattern Request", {"status": ["in", ["Requested", "In Manufacturing", "QC Pending"]]}),
		"pending_rm_qc": frappe.db.count("Foundry Raw Material QC", {"qc_status": "Pending"}),
		"pending_sand_qc": frappe.db.count("Foundry Sand Batch", {"qc_status": "Pending"}),
		"pending_test_bars": frappe.db.count("Foundry Test Bar QC", {"result": "Pending"}),
		"pending_mould_qc": frappe.db.count("Foundry Moulding", {"qc_status": "Pending"}),
		"unpaid_labour_entries": frappe.db.count("Foundry Labour Entry", {"docstatus": 1, "paid": 0}),
	}


@frappe.whitelist()
def check_raw_material_reorder(item_code=None, warehouse=None):
	"""Check Bin actual + incoming vs Item Reorder level and return shortfall."""
	filters = {}
	if item_code:
		filters["parent"] = item_code
	if warehouse:
		filters["warehouse"] = warehouse
	reorders = frappe.get_all(
		"Item Reorder",
		filters=filters,
		fields=["parent as item_code", "warehouse", "warehouse_reorder_level", "warehouse_reorder_qty"],
	)
	shortfalls = []
	for r in reorders:
		actual, ordered = frappe.db.get_value(
			"Bin", {"item_code": r.item_code, "warehouse": r.warehouse}, ["actual_qty", "ordered_qty"]
		) or (0.0, 0.0)
		usable = (actual or 0.0) + (ordered or 0.0)
		if usable < (r.warehouse_reorder_level or 0.0):
			shortfalls.append(
				{
					"item_code": r.item_code,
					"warehouse": r.warehouse,
					"usable_qty": usable,
					"reorder_level": r.warehouse_reorder_level,
					"required_qty": max((r.warehouse_reorder_qty or 0.0), (r.warehouse_reorder_level or 0.0) - usable),
				}
			)
	return shortfalls
