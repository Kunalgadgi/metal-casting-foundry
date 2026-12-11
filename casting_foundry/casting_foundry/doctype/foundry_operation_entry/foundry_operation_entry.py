import frappe
from frappe import _
from frappe.model.document import Document


class FoundryOperationEntry(Document):
	def validate(self):
		if self.casting_lot:
			blocked = frappe.db.exists(
				"Foundry Operation Entry",
				{
					"casting_lot": self.casting_lot,
					"docstatus": 1,
					"qc_result": ["in", ["Pending", "Rejected"]],
					"name": ["!=", self.name],
				},
			)
			if blocked:
				frappe.throw(
					_("Cannot proceed: prior Operation {0} for Casting Lot {1} has Pending/Rejected QC.").format(
						blocked, self.casting_lot
					)
				)
