import frappe
from frappe.model.document import Document


def _ensure_qc_procedure():
	proc_name = "Foundry Quality Control"
	if not frappe.db.exists("Quality Procedure", proc_name):
		frappe.get_doc({
			"doctype": "Quality Procedure",
			"quality_procedure_name": proc_name,
		}).insert(ignore_permissions=True)
	return proc_name


class FoundryTestBarQC(Document):
	def on_submit(self):
		if self.result == "Approved" and self.heat:
			frappe.db.set_value("Foundry Heat", self.heat, "status", "Approved")
		elif self.result == "Rejected" and frappe.db.exists("DocType", "Non Conformance"):
			ncr = frappe.get_doc(
				{
					"doctype": "Non Conformance",
					"subject": f"Failed Test Bar QC: {self.name} (Heat {self.heat})",
					"procedure": _ensure_qc_procedure(),
					"status": "Open",
					"details": self.corrective_alloy_addition or "Spectrometer/QTM Test Bar rejected.",
				}
			)
			ncr.insert(ignore_permissions=True)
