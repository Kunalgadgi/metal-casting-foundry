import unittest
import frappe
from casting_foundry.casting_foundry.page.foundry_shop_floor.foundry_shop_floor import (
	get_shop_floor_context,
	save_shop_floor_step,
)


class TestShopFloorWorkflow(unittest.TestCase):
	def test_single_company_and_settings_rates(self):
		companies = frappe.get_all("Company", pluck="name")
		self.assertEqual(companies, ["EDCons (MKS) Castings Pvt. Ltd."])
		ctx = get_shop_floor_context()
		self.assertEqual(ctx["company"], "EDCons (MKS) Castings Pvt. Ltd.")
		self.assertGreater(ctx["settings"]["default_piece_rate"], 0)
		self.assertGreater(ctx["settings"]["default_furnace_capacity_kg"], 0)

	def test_dynamic_8_step_workflow_and_validation(self):
		# Validation check: empty furnace in Step 1 must fail
		with self.assertRaises(frappe.ValidationError):
			save_shop_floor_step(1, {"furnace": "", "metal_grade": "SG-400", "charge_kg": 1000, "molten_kg": 900}, {})

		state = {}
		state = save_shop_floor_step(1, {"furnace": "IF-1", "metal_grade": "SG-400", "charge_kg": 1000, "molten_kg": 910}, state)["state"]
		self.assertTrue(state.get("heat"))

		state = save_shop_floor_step(2, {"sand_type": "Green Sand", "new_sand_kg": 120, "reclaimed_sand_kg": 220, "moisture_pct": 3.4, "gcs": 1150}, state)["state"]
		self.assertTrue(state.get("sand_batch"))

		state = save_shop_floor_step(3, {"mould_quantity": 20, "pour_weight_kg": 880, "good_castings": 19, "shakeout_rejected": 1}, state)["state"]
		self.assertTrue(state.get("shakeout_lot"))

		state = save_shop_floor_step(4, {"sb_input_qty": 19, "sb_accepted_qty": 19, "sb_rejected_qty": 0}, state)["state"]
		self.assertTrue(state.get("shot_blast"))

		state = save_shop_floor_step(5, {"fin_input_qty": 19, "fin_accepted_qty": 18, "fin_rejected_qty": 1, "rate_basis": "Piece Rate", "labour_rate": 25}, state)["state"]
		self.assertEqual(state.get("labour_amount"), 450.0)

		state = save_shop_floor_step(6, {"ins_input_qty": 18, "ins_accepted_qty": 18, "ins_rejected_qty": 0}, state)["state"]
		self.assertTrue(state.get("inspect_op"))

		state = save_shop_floor_step(7, {"actual_load_kn": 400, "actual_hold_seconds": 60, "deflection_mm": 0.45, "load_result": "Approved"}, state)["state"]
		self.assertTrue(state.get("load_test"))

		state = save_shop_floor_step(8, {"final_qty_offered": 18, "final_approved_qty": 17, "final_rejected_qty": 1}, state)["state"]
		self.assertTrue(state.get("final_qc"))
