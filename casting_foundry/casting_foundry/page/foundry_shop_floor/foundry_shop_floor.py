import json
import frappe
from frappe import _
from frappe.utils import today


@frappe.whitelist()
def get_shop_floor_context():
	"""Return the single company, Foundry Settings rates, employees, items, and patterns."""
	fs = frappe.get_single("Foundry Settings")
	employees = frappe.get_all("Employee", filters={"status": "Active"}, fields=["name", "employee_name"])
	items = frappe.get_all("Item", filters={"is_stock_item": 1}, fields=["name", "item_name"], limit=50)
	patterns = frappe.get_all("Foundry Pattern", fields=["name", "pattern_name", "item"], limit=50)
	work_orders = frappe.get_all("Work Order", fields=["name", "production_item", "qty"], order_by="modified desc", limit=20)
	return {
		"company": fs.company,
		"settings": {
			"default_furnace_capacity_kg": fs.default_furnace_capacity_kg,
			"default_piece_rate": fs.default_piece_rate,
			"default_hourly_rate": fs.default_hourly_rate,
			"default_weight_rate": fs.default_weight_rate,
			"default_daily_wage": fs.default_daily_wage,
			"default_contractor_rate": fs.default_contractor_rate,
			"default_melting_power_rate": fs.default_melting_power_rate,
			"default_sand_cost_per_kg": fs.default_sand_cost_per_kg,
		},
		"employees": employees,
		"items": items,
		"patterns": patterns,
		"work_orders": work_orders,
	}


@frappe.whitelist()
def save_shop_floor_step(step_num, payload, state=None):
	"""Validate and persist a single Shop Floor step to MariaDB, returning updated doc refs."""
	step_num = int(step_num)
	data = json.loads(payload) if isinstance(payload, str) else (payload or {})
	state = json.loads(state) if isinstance(state, str) else (state or {})

	def _req(key, label):
		val = data.get(key)
		if val is None or val == "":
			frappe.throw(_("{0} is required before proceeding.").format(label))
		return val

	# Ensure minimal master items/pattern/WO exist if user uses quick defaults
	rm_item = data.get("rm_item") or frappe.db.get_value("Item", {"is_stock_item": 1}, "name")
	if not rm_item:
		rm_item = _ensure_quick_item("EDCON-RM-PIG-IRON", "Pig Iron Grade SG", "Kg", "72011000")

	fg_item = data.get("fg_item") or frappe.db.get_value("Item", {"name": ["!=", rm_item], "is_stock_item": 1}, "name") or rm_item
	op_emp = data.get("operator") or frappe.db.get_value("Employee", {"status": "Active"}, "name")
	qc_emp = data.get("qc_inspector") or op_emp

	if step_num == 1:
		# Step 1: Melt (Foundry Heat + Test Bar QC)
		furnace = _req("furnace", "Furnace")
		grade = _req("metal_grade", "Metal Grade")
		charge_kg = float(_req("charge_kg", "Charge Weight (KG)"))
		molten_kg = float(_req("molten_kg", "Actual Molten Metal (KG)"))
		if molten_kg > charge_kg:
			frappe.throw(_("Molten Metal (KG) cannot exceed Charge Weight (KG)."))

		if state.get("heat") and frappe.db.exists("Foundry Heat", state["heat"]):
			heat = frappe.get_doc("Foundry Heat", state["heat"])
			heat.furnace = furnace
			heat.metal_grade = grade
			heat.planned_charge_kg = charge_kg
			heat.actual_molten_metal_kg = molten_kg
			heat.power_kwh = float(data.get("power_kwh") or 0)
			heat.metal_temperature_c = float(data.get("metal_temperature_c") or 1400)
			if heat.charge_items:
				heat.charge_items[0].actual_weighed_kg = charge_kg
			heat.save(ignore_permissions=True)
		else:
			heat = frappe.get_doc({
				"doctype": "Foundry Heat",
				"heat_date": today(),
				"furnace": furnace,
				"operator": op_emp,
				"metal_grade": grade,
				"planned_charge_kg": charge_kg,
				"actual_molten_metal_kg": molten_kg,
				"power_kwh": float(data.get("power_kwh") or 550),
				"metal_temperature_c": float(data.get("metal_temperature_c") or 1410),
				"status": "Approved",
				"charge_items": [{"item": rm_item, "planned_kg": charge_kg, "actual_weighed_kg": charge_kg}],
			})
			heat.insert(ignore_permissions=True)
		state["heat"] = heat.name
		state["heat_ref"] = f"CI {heat.name[-3:]}"

	elif step_num == 2:
		# Step 2: Sand (Foundry Sand Batch)
		sand_type = _req("sand_type", "Sand Type")
		new_kg = float(_req("new_sand_kg", "New Sand (KG)"))
		rec_kg = float(data.get("reclaimed_sand_kg") or 0)
		moisture = float(_req("moisture_pct", "Moisture %"))
		gcs = float(_req("gcs", "GCS"))

		if state.get("sand_batch") and frappe.db.exists("Foundry Sand Batch", state["sand_batch"]):
			sb = frappe.get_doc("Foundry Sand Batch", state["sand_batch"])
			sb.sand_type = sand_type
			sb.new_sand_kg = new_kg
			sb.reclaimed_sand_kg = rec_kg
			sb.moisture_pct = moisture
			sb.gcs = gcs
			sb.qc_status = data.get("sand_qc_status") or "Approved"
			sb.save(ignore_permissions=True)
		else:
			sb = frappe.get_doc({
				"doctype": "Foundry Sand Batch",
				"sand_type": sand_type,
				"mixing_type": "Machine",
				"mixer_machine": data.get("mixer_machine") or "SM-01",
				"operator": op_emp,
				"batch_date": today(),
				"new_sand_kg": new_kg,
				"reclaimed_sand_kg": rec_kg,
				"silica_sand_kg": float(data.get("silica_sand_kg") or 20),
				"additives_kg": float(data.get("additives_kg") or 10),
				"water_kg": float(data.get("water_kg") or 10),
				"moisture_pct": moisture,
				"gcs": gcs,
				"qc_employee": qc_emp,
				"qc_status": data.get("sand_qc_status") or "Approved",
			})
			sb.insert(ignore_permissions=True)
		state["sand_batch"] = sb.name

	elif step_num == 3:
		# Step 3: Mould & Pour (Foundry Moulding + Pouring + Shakeout Lot)
		mould_qty = int(_req("mould_quantity", "Mould Quantity"))
		pour_wt = float(_req("pour_weight_kg", "Pour Weight (KG)"))
		good_pcs = int(_req("good_castings", "Good Castings"))
		rej_pcs = int(data.get("shakeout_rejected") or 0)

		pat = _ensure_quick_pattern(fg_item)
		wo = data.get("work_order") or None
		state["work_order"] = wo

		if state.get("mould") and frappe.db.exists("Foundry Moulding", state["mould"]):
			mld = frappe.get_doc("Foundry Moulding", state["mould"])
			mld.mould_quantity = mould_qty
			mld.moulds_inspected = mould_qty
			mld.save(ignore_permissions=True)
		else:
			mld = frappe.get_doc({
				"doctype": "Foundry Moulding",
				"work_order": wo,
				"pattern": pat,
				"sand_batch": state.get("sand_batch"),
				"moulding_method": data.get("moulding_method") or "Machine Moulding",
				"operator": op_emp,
				"mould_quantity": mould_qty,
				"moulds_inspected": mould_qty,
				"qc_inspector": qc_emp,
				"qc_status": "Approved",
			})
			mld.insert(ignore_permissions=True)
		state["mould"] = mld.name

		if state.get("pouring") and frappe.db.exists("Foundry Pouring Entry", state["pouring"]):
			pour = frappe.get_doc("Foundry Pouring Entry", state["pouring"])
			pour.moulds_poured = mould_qty
			pour.pour_weight_kg = pour_wt
			pour.poured_pieces = good_pcs + rej_pcs
			pour.save(ignore_permissions=True)
		else:
			pour = frappe.get_doc({
				"doctype": "Foundry Pouring Entry",
				"heat": state.get("heat"),
				"work_order": wo,
				"mould": mld.name,
				"moulds_poured": mould_qty,
				"pour_weight_kg": pour_wt,
				"pour_temperature_c": float(data.get("pour_temperature_c") or 1385),
				"poured_pieces": good_pcs + rej_pcs,
				"last_pour_of_heat": 1,
				"qc_inspector": qc_emp,
				"pouring_qc_result": "Approved",
			})
			pour.insert(ignore_permissions=True)
		state["pouring"] = pour.name

		if state.get("shakeout_lot") and frappe.db.exists("Foundry Shakeout Lot", state["shakeout_lot"]):
			shk = frappe.get_doc("Foundry Shakeout Lot", state["shakeout_lot"])
			shk.good_castings = good_pcs
			shk.rejected_castings = rej_pcs
			shk.save(ignore_permissions=True)
		else:
			shk = frappe.get_doc({
				"doctype": "Foundry Shakeout Lot",
				"heat": state.get("heat"),
				"pouring_entry": pour.name,
				"work_order": wo,
				"good_castings": good_pcs,
				"rejected_castings": rej_pcs,
				"reclaimed_sand_kg": float(data.get("reclaimed_sand_kg") or 200),
				"rejected_disposition": "Remelting" if rej_pcs else "",
			})
			shk.insert(ignore_permissions=True)
		state["shakeout_lot"] = shk.name

	elif step_num == 4:
		# Step 4: Shot Blast
		inp = int(_req("sb_input_qty", "Shot Blast Input Qty"))
		acc = int(_req("sb_accepted_qty", "Shot Blast Accepted Qty"))
		rej = int(data.get("sb_rejected_qty") or 0)
		if acc + rej > inp:
			frappe.throw(_("Accepted + Rejected cannot exceed Input Qty."))
		state["shot_blast"] = _upsert_op(
			state.get("shot_blast"), "Shot Blasting", state.get("shakeout_lot"), op_emp, qc_emp, inp, acc, rej, data.get("sb_machine") or "SB-01"
		)

	elif step_num == 5:
		# Step 5: Finish (Grinding + Labour Entry with Rate from Foundry Settings)
		inp = int(_req("fin_input_qty", "Finishing Input Qty"))
		acc = int(_req("fin_accepted_qty", "Finishing Accepted Qty"))
		rej = int(data.get("fin_rejected_qty") or 0)
		rate = float(_req("labour_rate", "Approved Labour Rate"))
		rate_basis = _req("rate_basis", "Rate Basis")
		if acc + rej > inp:
			frappe.throw(_("Accepted + Rejected cannot exceed Input Qty."))

		op_name = _upsert_op(
			state.get("finish_op"), "Grinding", state.get("shakeout_lot"), op_emp, qc_emp, inp, acc, rej, data.get("fin_machine") or "GRIND-01"
		)
		state["finish_op"] = op_name

		if state.get("labour_entry") and frappe.db.exists("Foundry Labour Entry", state["labour_entry"]):
			lb = frappe.get_doc("Foundry Labour Entry", state["labour_entry"])
			lb.accepted_pcs = acc
			lb.rate_basis = rate_basis
			lb.approved_rate = rate
			lb.save(ignore_permissions=True)
		else:
			lb = frappe.get_doc({
				"doctype": "Foundry Labour Entry",
				"employee": op_emp,
				"operation_entry": op_name,
				"casting_lot": state.get("shakeout_lot"),
				"work_order": state.get("work_order"),
				"accepted_pcs": acc,
				"hours": float(data.get("labour_hours") or 4.0),
				"weight_kg": float(data.get("labour_weight_kg") or acc * 10),
				"rate_basis": rate_basis,
				"approved_rate": rate,
				"labour_supervisor": qc_emp,
			})
			lb.insert(ignore_permissions=True)
		state["labour_entry"] = lb.name
		state["labour_amount"] = lb.total_amount

	elif step_num == 6:
		# Step 6: Inspect (Visual Inspection)
		inp = int(_req("ins_input_qty", "Inspection Input Qty"))
		acc = int(_req("ins_accepted_qty", "Inspection Accepted Qty"))
		rej = int(data.get("ins_rejected_qty") or 0)
		if acc + rej > inp:
			frappe.throw(_("Accepted + Rejected cannot exceed Input Qty."))
		state["inspect_op"] = _upsert_op(
			state.get("inspect_op"), "Visual Inspection", state.get("shakeout_lot"), op_emp, qc_emp, inp, acc, rej, "QC-BENCH-01"
		)

	elif step_num == 7:
		# Step 7: Load Test
		load_kn = float(_req("actual_load_kn", "Actual Load (kN)"))
		hold_sec = int(_req("actual_hold_seconds", "Hold Time (Seconds)"))
		defl = float(data.get("deflection_mm") or 0)
		result = _req("load_result", "Load Test Result")
		if state.get("load_test") and frappe.db.exists("Foundry Load Test", state["load_test"]):
			lt = frappe.get_doc("Foundry Load Test", state["load_test"])
			lt.actual_load_kn = load_kn
			lt.actual_hold_seconds = hold_sec
			lt.deflection_mm = defl
			lt.result = result
			lt.save(ignore_permissions=True)
		else:
			lt = frappe.get_doc({
				"doctype": "Foundry Load Test",
				"work_order": state.get("work_order"),
				"casting_lot": state.get("shakeout_lot"),
				"sample_id": data.get("sample_id") or "SAMPLE-01",
				"test_machine": data.get("test_machine") or "UTM-400KN",
				"actual_load_kn": load_kn,
				"actual_hold_seconds": hold_sec,
				"deflection_mm": defl,
				"qc_inspector": qc_emp,
				"result": result,
			})
			lt.insert(ignore_permissions=True)
		state["load_test"] = lt.name

	elif step_num == 8:
		# Step 8: Rejections & Final QC
		offered = int(_req("final_qty_offered", "Final Qty Offered"))
		approved = int(_req("final_approved_qty", "Final Approved Qty"))
		rejected = int(data.get("final_rejected_qty") or 0)
		if approved + rejected > offered:
			frappe.throw(_("Approved + Rejected Qty cannot exceed Qty Offered."))

		if state.get("final_qc") and frappe.db.exists("Foundry Final QC", state["final_qc"]):
			fqc = frappe.get_doc("Foundry Final QC", state["final_qc"])
			fqc.qty_offered = offered
			fqc.approved_qty = approved
			fqc.rejected_qty = rejected
			fqc.ready_for_packing = 1 if approved > 0 else 0
			fqc.save(ignore_permissions=True)
		else:
			fqc = frappe.get_doc({
				"doctype": "Foundry Final QC",
				"work_order": state.get("work_order"),
				"casting_lot": state.get("shakeout_lot"),
				"qty_offered": offered,
				"dimensional_inspection": "Pass",
				"marking_verified": 1,
				"quantity_verified": 1,
				"visual_qc": "Pass",
				"qtm_status": "Pass",
				"load_test_status": "Pass",
				"ready_for_packing": 1 if approved > 0 else 0,
				"approved_qty": approved,
				"rejected_qty": rejected,
				"qc_inspector": qc_emp,
			})
			fqc.insert(ignore_permissions=True)
		state["final_qc"] = fqc.name

	frappe.db.commit()
	return {"state": state, "saved_step": step_num}


def _upsert_op(existing_name, op_name, casting_lot, op_emp, qc_emp, inp, acc, rej, machine):
	if existing_name and frappe.db.exists("Foundry Operation Entry", existing_name):
		doc = frappe.get_doc("Foundry Operation Entry", existing_name)
		doc.input_qty = inp
		doc.accepted_qty = acc
		doc.rejected_qty = rej
		doc.save(ignore_permissions=True)
		return doc.name
	doc = frappe.get_doc({
		"doctype": "Foundry Operation Entry",
		"operation": op_name,
		"casting_lot": casting_lot,
		"operator": op_emp,
		"machine_id": machine,
		"input_qty": inp,
		"accepted_qty": acc,
		"rejected_qty": rej,
		"qc_inspector": qc_emp,
		"qc_result": "Approved",
	})
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_quick_item(item_code, item_name, uom, hsn):
	if not frappe.db.exists("Item", item_code):
		frappe.get_doc({
			"doctype": "Item",
			"item_code": item_code,
			"item_name": item_name,
			"item_group": "All Item Groups",
			"stock_uom": uom,
			"gst_hsn_code": hsn,
			"is_stock_item": 1,
		}).insert(ignore_permissions=True)
	return item_code


def _ensure_quick_pattern(fg_item):
	pat = f"PAT-{fg_item}"
	if not frappe.db.exists("Foundry Pattern", pat):
		frappe.get_doc({
			"doctype": "Foundry Pattern",
			"pattern_code": pat,
			"pattern_name": f"{fg_item} Pattern",
			"item": fg_item,
			"status": "Available",
		}).insert(ignore_permissions=True)
	return pat


def _ensure_quick_work_order(fg_item, rm_item, qty):
	company = frappe.db.get_single_value("Foundry Settings", "company")
	wh = frappe.db.get_single_value("Foundry Settings", "finished_goods_warehouse")
	wip = frappe.db.get_single_value("Foundry Settings", "casting_wip_warehouse")
	bom = frappe.db.get_value("BOM", {"item": fg_item, "company": company, "is_active": 1, "docstatus": 1}, "name")
	if not bom:
		b = frappe.get_doc({
			"doctype": "BOM",
			"item": fg_item,
			"company": company,
			"quantity": 1,
			"items": [{"item_code": rm_item, "qty": 10, "rate": 65}],
		})
		b.insert(ignore_permissions=True)
		b.submit()
		bom = b.name
	wo = frappe.get_doc({
		"doctype": "Work Order",
		"production_item": fg_item,
		"bom_no": bom,
		"qty": qty,
		"company": company,
		"wip_warehouse": wip,
		"fg_warehouse": wh,
	})
	wo.insert(ignore_permissions=True)
	return wo.name
