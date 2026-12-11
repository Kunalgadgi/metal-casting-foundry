import frappe
from frappe import _
from frappe.model.document import Document


class FoundryPackingEntry(Document):
	def validate(self):
		approved = frappe.db.exists(
			"Foundry Final QC",
			{"casting_lot": self.casting_lot, "ready_for_packing": 1, "docstatus": 1},
		)
		if not approved:
			frappe.throw(_("Casting Lot {0} has no submitted Final QC marked Ready for Packing.").format(self.casting_lot))
