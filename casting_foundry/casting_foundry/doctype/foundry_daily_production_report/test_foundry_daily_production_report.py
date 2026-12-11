import unittest
import frappe


class TestExcelCoverage(unittest.TestCase):
	def tearDown(self):
		frappe.db.rollback()

	def test_daily_production_report_totals(self):
		item = frappe.db.get_value("Item", {}, "name")
		if not item:
			self.skipTest("No Item available in test DB")

		doc = frappe.get_doc(
			{
				"doctype": "Foundry Daily Production Report",
				"report_type": "Production (FAR)",
				"production_date": frappe.utils.today(),
				"shift": "Day",
				"items": [
					{"item": item, "grade": "FG-200", "total_pcs": 10, "total_wt_kg": 150.5},
					{"item": item, "grade": "FG-200", "total_pcs": 5, "total_wt_kg": 75.0},
				],
			}
		).insert()
		self.assertEqual(doc.total_pcs, 15)
		self.assertAlmostEqual(doc.total_kgs, 225.5)

	def test_meter_reading_calculations(self):
		main = frappe.get_doc(
			{
				"doctype": "Foundry Meter Reading",
				"meter_type": "Main VCB Incoming",
				"reading_date": frappe.utils.today(),
				"previous_kwh": 1000.0,
				"kwh_reading": 1250.0,
			}
		).insert()
		self.assertAlmostEqual(main.consumed_kwh, 250.0)

		furnace = frappe.get_doc(
			{
				"doctype": "Foundry Meter Reading",
				"meter_type": "Furnace VCB",
				"reading_date": frappe.utils.today(),
				"previous_kwh": 1039.76,
				"kwh_reading": 1041.79,
				"heats_400kg": 8,
				"heats_1000kg": 0,
			}
		).insert()
		self.assertAlmostEqual(furnace.consumed_kwh, 2030.0, places=2)
		self.assertAlmostEqual(furnace.avg_per_mt, 2030.0 / 3.2, places=2)

	def test_pattern_balance_qty(self):
		item = frappe.db.get_value("Item", {}, "name")
		if not item:
			self.skipTest("No Item available in test DB")

		pat = frappe.get_doc(
			{
				"doctype": "Foundry Pattern",
				"pattern_code": f"PAT-TEST-{frappe.generate_hash(length=6)}",
				"pattern_name": "Test Pattern Master",
				"item": item,
				"receiving_qty": 10,
				"return_qty": 3,
				"pattern_material": "Cast Iron",
			}
		).insert()
		self.assertAlmostEqual(pat.balance_qty, 7.0)

	def test_standalone_logs_creation(self):
		bd = frappe.get_doc(
			{
				"doctype": "Foundry Breakdown Log",
				"breakdown_date": frappe.utils.today(),
				"breakdown_time": "10:15:00",
				"equipment_machine": "Shot Blasting M/C 1",
				"breakdown_details": "Belt slip",
			}
		).insert()
		self.assertTrue(bd.name)

		wm = frappe.get_doc(
			{
				"doctype": "Foundry Weekly Maintenance",
				"maintenance_date": frappe.utils.today(),
				"contractor_name": "ABC Contractors",
				"no_of_workers": 1,
				"workers": [{"worker_name": "Ramesh", "designation": "Fitter"}],
				"jobs": [{"job_description": "Furnace lining check"}],
			}
		).insert()
		self.assertTrue(wm.name)

		md = frappe.get_doc(
			{
				"doctype": "Foundry Manpower Deployment",
				"deployment_date": frappe.utils.today(),
				"group_name": "Group A",
				"workers": [{"employee_name": "Suresh", "profile": "Moulder", "hand_moulding": 1}],
			}
		).insert()
		self.assertTrue(md.name)

		mc = frappe.get_doc(
			{
				"doctype": "Foundry Maintenance Checklist",
				"checklist_type": "Production-FM Maintenance",
				"checklist_date": frappe.utils.today(),
				"department": "FM Line",
				"checklist_items": [{"task_name": "Cleaning of sensors", "frequency": "2/DY"}],
			}
		).insert()
		self.assertTrue(mc.name)
