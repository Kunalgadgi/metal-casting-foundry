import frappe
from frappe.model.document import Document


class FoundryLoadTest(Document):
	def on_submit(self):
		if self.result == "Rejected" and frappe.db.exists("DocType", "Non Conformance"):
			proc_name = "Foundry Quality Control"
			if not frappe.db.exists("Quality Procedure", proc_name):
				frappe.get_doc({
					"doctype": "Quality Procedure",
					"quality_procedure_name": proc_name,
				}).insert(ignore_permissions=True)
			ncr = frappe.get_doc(
				{
					"doctype": "Non Conformance",
					"subject": f"Failed Load Test: {self.name} (Lot {self.casting_lot})",
					"procedure": proc_name,
					"status": "Open",
					"details": f"Load: {self.actual_load_kn} kN, Crack Observed: {self.crack_observed}",
				}
			)
			ncr.insert(ignore_permissions=True)
