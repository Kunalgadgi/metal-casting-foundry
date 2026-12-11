import unittest
import frappe


class TestFoundryCore(unittest.TestCase):
	def test_sand_batch_total_calculation(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Sand Batch",
			"sand_type": "Green Sand",
			"operator": "EMP-TEST",
			"new_sand_kg": 100,
			"reclaimed_sand_kg": 250,
			"silica_sand_kg": 50,
			"additives_kg": 10,
			"water_kg": 15,
		})
		doc.validate()
		self.assertEqual(doc.total_prepared_sand_kg, 425.0)

	def test_heat_yield_and_loss_calculation(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Heat",
			"furnace": "IF-1",
			"operator": "EMP-TEST",
			"metal_grade": "SG-400",
			"planned_charge_kg": 1000.0,
			"actual_molten_metal_kg": 900.0,
			"charge_items": [
				{"item": "PIG-IRON", "actual_weighed_kg": 600.0},
				{"item": "SCRAP", "actual_weighed_kg": 400.0},
			],
		})
		doc.validate()
		self.assertEqual(doc.actual_charge_kg, 1000.0)
		self.assertEqual(doc.slag_spill_loss_kg, 100.0)
		self.assertEqual(doc.metal_yield_pct, 90.0)

	def test_labour_entry_piece_rate(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Labour Entry",
			"employee": "EMP-TEST",
			"rate_basis": "Piece Rate",
			"accepted_pcs": 120,
			"approved_rate": 15.0,
		})
		doc.validate()
		self.assertEqual(doc.total_amount, 1800.0)

	def test_final_qc_blocks_failed_checks(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Final QC",
			"work_order": "WO-TEST",
			"casting_lot": "SHK-TEST",
			"qty_offered": 10,
			"dimensional_inspection": "Fail",
			"ready_for_packing": 1,
		})
		with self.assertRaises(frappe.ValidationError):
			doc.validate()

	def test_customer_material_balance_validation(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Customer Material",
			"customer": "CUST-TEST",
			"item": "METAL-TEST",
			"warehouse": "WH-TEST",
			"received_weight_kg": 500.0,
			"accepted_weight_kg": 450.0,
			"rejected_weight_kg": 50.0,
			"consumed_weight_kg": 200.0,
			"returned_scrap_kg": 25.0,
		})
		doc.validate()
		self.assertEqual(doc.remaining_balance_kg, 225.0)

	def test_shakeout_lot_number_generation(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Shakeout Lot",
			"heat": "HEAT-2026-00001",
			"pouring_entry": "POUR-2026-00001",
			"work_order": "WO-2026-00001",
			"good_castings": 48,
		})
		doc.validate()
		self.assertEqual(doc.casting_lot_number, "HEAT-2026-00001-WO-2026-00001")

	def test_raw_material_qc_weight_guard(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Raw Material QC",
			"item": "PIG-IRON",
			"actual_weighed_kg": 100.0,
			"approved_qty_kg": 80.0,
			"rejected_qty_kg": 30.0,
			"qc_inspector": "EMP-TEST",
		})
		with self.assertRaises(frappe.ValidationError):
			doc.validate()

	def test_pouring_blocks_unapproved_heat(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Pouring Entry",
			"heat": "HEAT-NONEXISTENT",
			"work_order": "WO-TEST",
			"mould": "MLD-NONEXISTENT",
			"moulds_poured": 5,
			"pour_weight_kg": 100.0,
			"poured_pieces": 10,
		})
		with self.assertRaises(frappe.ValidationError):
			doc.validate()

	def test_moulding_inspected_guard(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Moulding",
			"work_order": "WO-TEST",
			"pattern": "PAT-TEST",
			"sand_batch": "SB-TEST",
			"operator": "EMP-TEST",
			"mould_quantity": 10,
			"moulds_inspected": 12,
		})
		with self.assertRaises(frappe.ValidationError):
			doc.validate()

	def test_final_qc_quantity_guard(self):
		doc = frappe.get_doc({
			"doctype": "Foundry Final QC",
			"work_order": "WO-TEST",
			"casting_lot": "SHK-TEST",
			"qty_offered": 10,
			"approved_qty": 8,
			"rejected_qty": 5,
		})
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
