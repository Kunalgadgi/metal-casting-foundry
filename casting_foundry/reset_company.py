import frappe


def reset_and_create_single_company():
	"""Remove all existing companies & related references cleanly, then create only EDCons (MKS) Castings Pvt. Ltd."""
	frappe.db.set_single_value("Global Defaults", "default_company", None)

	# 1. Clean all Foundry transactional & master tables first
	foundry_tables = [
		"Foundry Packing Entry",
		"Foundry Final QC",
		"Foundry Load Test",
		"Foundry Labour Entry",
		"Foundry Operation Entry",
		"Foundry Shakeout Lot",
		"Foundry Pouring Entry",
		"Foundry Moulding",
		"Foundry Test Bar QC",
		"Foundry Heat",
		"Foundry Sand Batch",
		"Foundry Raw Material QC",
		"Foundry Customer Material",
		"Foundry Pattern Request",
		"Foundry Pattern",
	]
	for dt in foundry_tables:
		frappe.db.sql(f"DELETE FROM `tab{dt}`")
	frappe.db.sql("DELETE FROM `tabFoundry Charge Allocation`")
	frappe.db.sql("DELETE FROM `tabFoundry Pattern Repair`")
	frappe.db.sql("DELETE FROM `tabNon Conformance`")
	frappe.db.sql("DELETE FROM `tabWork Order`")
	frappe.db.sql("DELETE FROM `tabBOM Item`")
	frappe.db.sql("DELETE FROM `tabBOM`")
	frappe.db.sql("DELETE FROM `tabEmployee`")
	frappe.db.commit()

	# 2. Clean all company-linked child/parent tables across the entire schema (prevents orphan references)
	company_tables = frappe.db.sql(
		"""
		SELECT TABLE_NAME FROM information_schema.COLUMNS
		WHERE TABLE_SCHEMA = DATABASE() AND COLUMN_NAME = 'company' AND TABLE_NAME LIKE 'tab%'
		""",
		pluck=True,
	)
	skip_tables = {"tabCompany", "tabUser", "tabDefaultValue", "tabSingles"}
	for tbl in company_tables:
		if tbl in skip_tables:
			continue
		frappe.db.sql(f"DELETE FROM `{tbl}` WHERE company IS NOT NULL AND company != ''")

	# Also clear company-specific Single values (GST Settings, Accounts Settings, etc.)
	frappe.db.sql("DELETE FROM `tabCompany`")
	frappe.db.commit()

	# 3. Create ONLY ONE Company: EDCons (MKS) Castings Pvt. Ltd.
	company_name = "EDCons (MKS) Castings Pvt. Ltd."
	comp_doc = frappe.get_doc({
		"doctype": "Company",
		"company_name": company_name,
		"abbr": "EDCON",
		"country": "India",
		"default_currency": "INR",
		"domain": "Manufacturing",
		"chart_of_accounts": "Standard with Numbers",
		"phone_no": "+91-22-40001234",
		"email": "info@edconcastings.com",
		"website": "https://edconcastings.com",
		"tax_id": "27AABCE1234F1Z5",
		"date_of_establishment": "2010-04-01",
		"company_description": "EDCons (MKS) Castings Pvt. Ltd. — Smart Foundry & Precision Castings",
	})
	comp_doc.insert(ignore_permissions=True)
	frappe.db.set_single_value("Global Defaults", "default_company", company_name)

	# 4. Ensure all 6 dedicated Foundry Warehouses exist under this Company
	parent_wh = frappe.db.get_value("Warehouse", {"company": company_name, "is_group": 1}, "name")
	wh_map = {}
	for label in [
		"Approved RM Store",
		"Rejected RM Store",
		"Melting WIP",
		"Casting WIP",
		"Reclaimed Sand Store",
		"Finished Goods Store",
	]:
		wh_name = f"{label} - EDCON"
		if not frappe.db.exists("Warehouse", wh_name):
			wh = frappe.get_doc({
				"doctype": "Warehouse",
				"warehouse_name": label,
				"company": company_name,
				"parent_warehouse": parent_wh,
				"is_group": 0,
			})
			wh.insert(ignore_permissions=True)
			wh_name = wh.name
		wh_map[label] = wh_name

	# 5. Populate ALL fields and rates in Foundry Settings
	fs = frappe.get_single("Foundry Settings")
	fs.company = company_name
	fs.default_furnace_capacity_kg = 1000.0
	fs.default_finishing_route = "Visual Inspection\nShot Blasting\nGrinding\nWelding / Repair\nHeat Treatment\nPainting"
	fs.approved_rm_warehouse = wh_map["Approved RM Store"]
	fs.rejected_rm_warehouse = wh_map["Rejected RM Store"]
	fs.melting_wip_warehouse = wh_map["Melting WIP"]
	fs.casting_wip_warehouse = wh_map["Casting WIP"]
	fs.reclaimed_sand_warehouse = wh_map["Reclaimed Sand Store"]
	fs.finished_goods_warehouse = wh_map["Finished Goods Store"]
	fs.default_piece_rate = 25.0
	fs.default_hourly_rate = 120.0
	fs.default_weight_rate = 4.5
	fs.default_daily_wage = 650.0
	fs.default_contractor_rate = 30.0
	fs.default_melting_power_rate = 8.5
	fs.default_sand_cost_per_kg = 2.2
	fs.save(ignore_permissions=True)

	# 6. Ensure Shop-Floor Employees connected to this single company
	for fname in ("Rajesh Operator", "Priya QC Inspector"):
		frappe.get_doc({
			"doctype": "Employee",
			"first_name": fname,
			"gender": "Male" if "Rajesh" in fname else "Female",
			"date_of_birth": "1992-05-10",
			"date_of_joining": "2024-01-01",
			"company": company_name,
			"status": "Active",
		}).insert(ignore_permissions=True)

	frappe.db.commit()
	return {"company": company_name, "warehouses": wh_map, "rates_saved": True}
