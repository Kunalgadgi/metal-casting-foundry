import frappe
from frappe import _
from frappe.model.document import Document


class FoundryPouringEntry(Document):
	def validate(self):
		heat_status = frappe.db.get_value("Foundry Heat", self.heat, "status")
		if heat_status not in ("Approved", "Pouring"):
			frappe.throw(_("Heat {0} must be QC Approved before pouring.").format(self.heat))
		mould_qc = frappe.db.get_value("Foundry Moulding", self.mould, "qc_status")
		if mould_qc != "Approved":
			frappe.throw(_("Mould {0} must be QC Approved before pouring.").format(self.mould))
