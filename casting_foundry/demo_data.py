import frappe
from frappe.utils import add_days, today


@frappe.whitelist()
def create_4_batch_demo_entries():
	"""Create 4 complete batch-wise demo entries with customer-supplied metal and multi-stage rejections."""
	company = "EDCons (MKS) Castings Pvt. Ltd."
	fs = frappe.get_single("Foundry Settings")
	wh_rm = fs.approved_rm_warehouse
	wh_wip = fs.casting_wip_warehouse
	wh_fg = fs.finished_goods_warehouse

	op_emp = frappe.db.get_value("Employee", {"company": company, "first_name": ["like", "%Rajesh%"]}, "name") or frappe.db.get_value("Employee", {"company": company}, "name")
	qc_emp = frappe.db.get_value("Employee", {"company": company, "first_name": ["like", "%Priya%"]}, "name") or op_emp

	# Ensure supplier
	supplier = frappe.db.get_value("Supplier", {}, "name")
	if not supplier:
		sup = frappe.get_doc({"doctype": "Supplier", "supplier_name": "Maharashtra Pig Iron Corp", "supplier_group": "All Supplier Groups"})
		sup.insert(ignore_permissions=True)
		supplier = sup.name

	item_group = frappe.db.get_value("Item Group", {"is_group": 0}, "name") or "All Item Groups"
	cust_group = frappe.db.get_value("Customer Group", {"is_group": 0}, "name") or "Commercial"
	territory = frappe.db.get_value("Territory", {"is_group": 0}, "name") or "India"

	# Ensure RM & FG items
	def ensure_item(code, name, uom, hsn):
		if not frappe.db.exists("Item", code):
			frappe.get_doc({
				"doctype": "Item",
				"item_code": code,
				"item_name": name,
				"item_group": item_group,
				"stock_uom": uom,
				"gst_hsn_code": hsn,
				"is_stock_item": 1,
			}).insert(ignore_permissions=True)
		return code

	rm_company_item = ensure_item("EDCON-PIG-IRON", "Company SG Pig Iron", "Kg", "72011000")
	rm_cust_item = ensure_item("CUST-SCRAP-ALLOY", "Customer Supplied Alloy Scrap", "Kg", "72044900")

	scenarios = [
		{
			"customer": "Bharat Forge Castings",
			"item": "BFC-VALVE-BODY",
			"item_name": "Valve Body SG-400",
			"marking": "M-BFC-15",
			"qty": 15,
			"rate": 1450,
			"cust_batch": "CUST-BFC-B01",
			"gate_pass": "GP-2026-101",
			"cust_rec_kg": 500,
			"cust_acc_kg": 480,
			"cust_rej_kg": 20,
			"cust_use_kg": 240,
			"cust_rate_kg": 62,
			"comp_use_kg": 0,
			"molten_kg": 220,
			"shake_good": 14,
			"shake_rej": 1,
			"sb_rej": 0,
			"grind_rej": 1,
			"fqc_rej": 0,
			"retest_tb": False,
		},
		{
			"customer": "Tata Heavy Engineering",
			"item": "THE-GEAR-HOUSING",
			"item_name": "Heavy Gear Housing",
			"marking": "M-THE-25",
			"qty": 25,
			"rate": 2100,
			"cust_batch": "CUST-THE-B02",
			"gate_pass": "GP-2026-102",
			"cust_rec_kg": 800,
			"cust_acc_kg": 770,
			"cust_rej_kg": 30,
			"cust_use_kg": 450,
			"cust_rate_kg": 68,
			"comp_use_kg": 0,
			"molten_kg": 415,
			"shake_good": 23,
			"shake_rej": 2,
			"sb_rej": 1,
			"grind_rej": 0,
			"fqc_rej": 1,
			"retest_tb": True,
		},
		{
			"customer": "Kirloskar Pumps Ltd",
			"item": "KPL-PUMP-CASING",
			"item_name": "Centrifugal Pump Casing",
			"marking": "M-KPL-12",
			"qty": 12,
			"rate": 1850,
			"cust_batch": "CUST-KPL-B03",
			"gate_pass": "GP-2026-103",
			"cust_rec_kg": 400,
			"cust_acc_kg": 390,
			"cust_rej_kg": 10,
			"cust_use_kg": 210,
			"cust_rate_kg": 65,
			"comp_use_kg": 0,
			"molten_kg": 192,
			"shake_good": 12,
			"shake_rej": 0,
			"sb_rej": 0,
			"grind_rej": 1,
			"fqc_rej": 1,
			"retest_tb": False,
		},
		{
			"customer": "Mahindra Industrial Parts",
			"item": "MIP-AXLE-HUB",
			"item_name": "Heavy Axle Hub",
			"marking": "M-MIP-30",
			"qty": 30,
			"rate": 1600,
			"cust_batch": "CUST-MIP-B04",
			"gate_pass": "GP-2026-104",
			"cust_rec_kg": 600,
			"cust_acc_kg": 580,
			"cust_rej_kg": 20,
			"cust_use_kg": 350,
			"cust_rate_kg": 60,
			"comp_use_kg": 250,
			"molten_kg": 545,
			"shake_good": 28,
			"shake_rej": 2,
			"sb_rej": 0,
			"grind_rej": 2,
			"fqc_rej": 1,
			"retest_tb": True,
		},
	]

	results = []
	for idx, sc in enumerate(scenarios, start=1):
		# Customer
		if not frappe.db.exists("Customer", sc["customer"]):
			frappe.get_doc({
				"doctype": "Customer",
				"customer_name": sc["customer"],
				"customer_group": cust_group,
				"territory": territory,
			}).insert(ignore_permissions=True)

		fg_item = ensure_item(sc["item"], sc["item_name"], "Nos", "73251000")

		# BOM
		bom_name = frappe.db.get_value("BOM", {"item": fg_item, "company": company, "is_active": 1, "docstatus": 1}, "name")
		if not bom_name:
			bom = frappe.get_doc({
				"doctype": "BOM",
				"item": fg_item,
				"company": company,
				"quantity": 1,
				"items": [{"item_code": rm_cust_item, "qty": 15, "rate": sc["cust_rate_kg"]}],
			})
			bom.insert(ignore_permissions=True)
			bom.submit()
			bom_name = bom.name

		# Pattern
		pat_code = f"PAT-{sc['item']}"
		if not frappe.db.exists("Foundry Pattern", pat_code):
			frappe.get_doc({
				"doctype": "Foundry Pattern",
				"pattern_code": pat_code,
				"pattern_name": f"{sc['item_name']} Pattern",
				"item": fg_item,
				"marking": sc["marking"],
				"ownership": "Customer",
				"customer": sc["customer"],
				"status": "Available",
				"condition": "Good",
				"capacity_per_mould": 1,
				"max_life_pours": 1200,
				"manufacturing_cost": 18000,
			}).insert(ignore_permissions=True)

		# Sales Order (Customer-Supplied Metal checked)
		so = frappe.get_doc({
			"doctype": "Sales Order",
			"customer": sc["customer"],
			"company": company,
			"transaction_date": today(),
			"delivery_date": add_days(today(), 10 + idx),
			"foundry_order_structure": "Marking-wise",
			"foundry_customer_supplied_metal": 1,
			"items": [{
				"item_code": fg_item,
				"qty": sc["qty"],
				"rate": sc["rate"],
				"delivery_date": add_days(today(), 10 + idx),
				"foundry_marking": sc["marking"],
				"foundry_pattern": pat_code,
			}],
		})
		so.insert(ignore_permissions=True)
		so.submit()

		# Customer-Supplied Material Batch
		cmat = frappe.get_doc({
			"doctype": "Foundry Customer Material",
			"customer": sc["customer"],
			"sales_order": so.name,
			"item": rm_cust_item,
			"grade": "SG-400",
			"customer_batch_no": sc["cust_batch"],
			"gate_pass_no": sc["gate_pass"],
			"warehouse": wh_rm,
			"agreed_rate_per_kg": sc["cust_rate_kg"],
			"received_weight_kg": sc["cust_rec_kg"],
			"accepted_weight_kg": sc["cust_acc_kg"],
			"rejected_weight_kg": sc["cust_rej_kg"],
			"qc_inspector": qc_emp,
			"qc_status": "Approved",
		})
		cmat.insert(ignore_permissions=True)
		cmat.submit()

		# Raw Material QC (Supplier batch for company metal if used, else incoming check record)
		rm_qc = frappe.get_doc({
			"doctype": "Foundry Raw Material QC",
			"supplier": supplier,
			"item": rm_company_item if sc["comp_use_kg"] else rm_cust_item,
			"grade": "SG-400",
			"supplier_batch_no": f"RM-B-2026-0{idx}",
			"heat_number": f"SUP-H-0{idx}",
			"actual_weighed_kg": sc["cust_rec_kg"],
			"certificate_reference": f"MTC-2026-0{idx}",
			"chemical_composition": "C: 3.65%, Si: 2.30%, Mn: 0.25%, S: 0.015%",
			"visual_inspection": "Pass",
			"approved_qty_kg": sc["cust_acc_kg"],
			"rejected_qty_kg": sc["cust_rej_kg"],
			"qc_inspector": qc_emp,
			"qc_status": "Approved",
		})
		rm_qc.insert(ignore_permissions=True)
		rm_qc.submit()

		# Sand Batch
		sand = frappe.get_doc({
			"doctype": "Foundry Sand Batch",
			"sand_type": "Green Sand",
			"mixing_type": "Machine",
			"mixer_machine": f"SM-0{idx}",
			"operator": op_emp,
			"batch_date": today(),
			"shift": "Day",
			"new_sand_kg": 100 + idx * 20,
			"reclaimed_sand_kg": 220 + idx * 15,
			"silica_sand_kg": 40,
			"additives_kg": 12,
			"water_kg": 10,
			"moisture_pct": 3.3,
			"gcs": 1160,
			"permeability": 98,
			"qc_employee": qc_emp,
			"qc_status": "Approved",
		})
		sand.insert(ignore_permissions=True)
		sand.submit()

		# Work Order
		wo = frappe.get_doc({
			"doctype": "Work Order",
			"production_item": fg_item,
			"bom_no": bom_name,
			"qty": sc["qty"],
			"company": company,
			"sales_order": so.name,
			"wip_warehouse": wh_wip,
			"fg_warehouse": wh_fg,
			"foundry_pattern": pat_code,
			"foundry_moulding_method": "Machine Moulding" if idx % 2 == 1 else "Manual Moulding",
			"foundry_marking": sc["marking"],
		})
		wo.insert(ignore_permissions=True)

		# Heat (using Customer Material Batch; notice no warehouse on company row so Stock Entry doesn't block on zero initial stock)
		charge_rows = [{
			"item": rm_cust_item,
			"customer_material": cmat.name,
			"planned_kg": sc["cust_use_kg"],
			"actual_weighed_kg": sc["cust_use_kg"],
		}]
		if sc["comp_use_kg"]:
			charge_rows.append({
				"item": rm_company_item,
				"planned_kg": sc["comp_use_kg"],
				"actual_weighed_kg": sc["comp_use_kg"],
			})

		heat = frappe.get_doc({
			"doctype": "Foundry Heat",
			"heat_date": today(),
			"furnace": f"IF-{(idx % 2) + 1} (1T)",
			"shift": "Day",
			"operator": op_emp,
			"metal_grade": "SG-400",
			"planned_charge_kg": sc["cust_use_kg"] + sc["comp_use_kg"],
			"metal_temperature_c": 1410,
			"holding_time_min": 22,
			"power_kwh": 420 + idx * 40,
			"actual_molten_metal_kg": sc["molten_kg"],
			"status": "QC Pending",
			"charge_items": charge_rows,
		})
		heat.insert(ignore_permissions=True)
		heat.submit()

		# Test Bar QC (optional fail + retest)
		retest_link = None
		if sc["retest_tb"]:
			tb_fail = frappe.get_doc({
				"doctype": "Foundry Test Bar QC",
				"heat": heat.name,
				"sample_number": f"S-{idx}A",
				"sample_date": today(),
				"qc_inspector": qc_emp,
				"metal_temperature_c": 1405,
				"result": "Rejected",
				"spectrometer_readings": "C: 3.12% (Low), Si: 1.88% (Low)",
				"corrective_alloy_addition": "Added 3 KG Carburizer + 2 KG FeSi",
			})
			tb_fail.insert(ignore_permissions=True)
			tb_fail.submit()
			retest_link = tb_fail.name

		tb_pass = frappe.get_doc({
			"doctype": "Foundry Test Bar QC",
			"heat": heat.name,
			"sample_number": f"S-{idx}B",
			"sample_date": today(),
			"qc_inspector": qc_emp,
			"metal_temperature_c": 1400,
			"result": "Approved",
			"retest_of": retest_link,
			"spectrometer_readings": "C: 3.58%, Si: 2.35%, Mg: 0.044% (OK)",
			"qtm_mechanical_readings": "Tensile: 430 MPa, Elongation: 15%",
		})
		tb_pass.insert(ignore_permissions=True)
		tb_pass.submit()

		# Moulding
		mould = frappe.get_doc({
			"doctype": "Foundry Moulding",
			"work_order": wo.name,
			"sales_order": so.name,
			"pattern": pat_code,
			"marking": sc["marking"],
			"sand_batch": sand.name,
			"moulding_method": "Machine Moulding" if idx % 2 == 1 else "Manual Moulding",
			"machine_id": f"MOLD-0{idx}",
			"operator": op_emp,
			"mould_quantity": sc["qty"],
			"moulds_inspected": sc["qty"],
			"sand_moisture_pct": 3.3,
			"mould_hardness": 85,
			"qc_inspector": qc_emp,
			"qc_status": "Approved",
		})
		mould.insert(ignore_permissions=True)
		mould.submit()

		# Pouring
		pour = frappe.get_doc({
			"doctype": "Foundry Pouring Entry",
			"heat": heat.name,
			"work_order": wo.name,
			"mould": mould.name,
			"moulds_poured": sc["qty"],
			"pour_weight_kg": sc["molten_kg"] - 10,
			"pour_temperature_c": 1385,
			"poured_pieces": sc["qty"],
			"last_pour_of_heat": 1,
			"qc_inspector": qc_emp,
			"pouring_qc_result": "Approved",
		})
		pour.insert(ignore_permissions=True)
		pour.submit()

		# Shakeout Lot
		shk = frappe.get_doc({
			"doctype": "Foundry Shakeout Lot",
			"heat": heat.name,
			"pouring_entry": pour.name,
			"work_order": wo.name,
			"sales_order": so.name,
			"good_castings": sc["shake_good"],
			"rejected_castings": sc["shake_rej"],
			"runner_riser_kg": 45 + idx * 10,
			"reclaimed_sand_kg": 280 + idx * 20,
			"rejected_disposition": "Remelting" if sc["shake_rej"] else "",
		})
		shk.insert(ignore_permissions=True)
		shk.submit()

		# Operations (Shot Blast -> Grinding -> Visual Inspection)
		cur_qty = sc["shake_good"]
		sb_acc = cur_qty - sc["sb_rej"]
		op_sb = frappe.get_doc({
			"doctype": "Foundry Operation Entry",
			"operation": "Shot Blasting",
			"casting_lot": shk.name,
			"operator": op_emp,
			"machine_id": "SB-01",
			"input_qty": cur_qty,
			"accepted_qty": sb_acc,
			"rejected_qty": sc["sb_rej"],
			"qc_inspector": qc_emp,
			"qc_result": "Approved",
		})
		op_sb.insert(ignore_permissions=True)
		op_sb.submit()

		gr_acc = sb_acc - sc["grind_rej"]
		op_gr = frappe.get_doc({
			"doctype": "Foundry Operation Entry",
			"operation": "Grinding",
			"casting_lot": shk.name,
			"operator": op_emp,
			"machine_id": "GRIND-01",
			"input_qty": sb_acc,
			"accepted_qty": gr_acc,
			"rejected_qty": sc["grind_rej"],
			"qc_inspector": qc_emp,
			"qc_result": "Approved",
		})
		op_gr.insert(ignore_permissions=True)
		op_gr.submit()

		# Labour Entry
		labour = frappe.get_doc({
			"doctype": "Foundry Labour Entry",
			"employee": op_emp,
			"operation_entry": op_gr.name,
			"casting_lot": shk.name,
			"work_order": wo.name,
			"accepted_pcs": gr_acc,
			"hours": 4.0,
			"weight_kg": gr_acc * 12,
			"rate_basis": "Piece Rate",
			"approved_rate": fs.default_piece_rate,
			"labour_supervisor": qc_emp,
		})
		labour.insert(ignore_permissions=True)
		labour.submit()

		# Load Test
		lt = frappe.get_doc({
			"doctype": "Foundry Load Test",
			"work_order": wo.name,
			"casting_lot": shk.name,
			"sample_id": f"SMP-{idx}",
			"test_machine": "UTM-400KN",
			"actual_load_kn": 400,
			"actual_hold_seconds": 60,
			"deflection_mm": 0.4,
			"qc_inspector": qc_emp,
			"result": "Approved",
		})
		lt.insert(ignore_permissions=True)
		lt.submit()

		# Final QC
		final_good = gr_acc - sc["fqc_rej"]
		fqc = frappe.get_doc({
			"doctype": "Foundry Final QC",
			"work_order": wo.name,
			"casting_lot": shk.name,
			"qty_offered": gr_acc,
			"dimensional_inspection": "Pass",
			"marking_verified": 1,
			"quantity_verified": 1,
			"visual_qc": "Pass",
			"qtm_status": "Pass",
			"load_test_status": "Pass",
			"ready_for_packing": 1,
			"approved_qty": final_good,
			"rejected_qty": sc["fqc_rej"],
			"qc_inspector": qc_emp,
		})
		fqc.insert(ignore_permissions=True)
		fqc.submit()

		# Packing Entry
		pack = frappe.get_doc({
			"doctype": "Foundry Packing Entry",
			"sales_order": so.name,
			"casting_lot": shk.name,
			"item": fg_item,
			"quantity": final_good,
			"package_number": f"PKG-{sc['cust_batch']}",
			"package_weight_kg": final_good * 12,
			"packing_employee": op_emp,
		})
		pack.insert(ignore_permissions=True)
		pack.submit()

		cmat.reload()
		total_rej = sc["shake_rej"] + sc["sb_rej"] + sc["grind_rej"] + sc["fqc_rej"]
		results.append({
			"customer": sc["customer"],
			"sales_order": so.name,
			"customer_material": cmat.name,
			"cust_batch": sc["cust_batch"],
			"cust_accepted_kg": cmat.accepted_weight_kg,
			"cust_consumed_kg": cmat.consumed_weight_kg,
			"cust_balance_kg": cmat.remaining_balance_kg,
			"ordered_pcs": sc["qty"],
			"rejected_pcs": total_rej,
			"packed_pcs": final_good,
			"heat": heat.name,
			"lot": shk.casting_lot_number,
			"labour_rs": labour.total_amount,
		})

	frappe.db.commit()
	return results
