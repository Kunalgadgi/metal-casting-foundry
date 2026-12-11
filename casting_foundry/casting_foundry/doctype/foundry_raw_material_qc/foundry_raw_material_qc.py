import frappe
from frappe import _
from frappe.model.document import Document


class FoundryRawMaterialQC(Document):
	def validate(self):
		approved = self.approved_qty_kg or 0.0
		rejected = self.rejected_qty_kg or 0.0
		weighed = self.actual_weighed_kg or 0.0
		if approved + rejected > weighed:
			frappe.throw(_("Approved + Rejected quantity cannot exceed Actual Weighed KG."))
