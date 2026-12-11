import frappe
from frappe import _
from frappe.model.document import Document


class FoundryCustomerMaterial(Document):
	def validate(self):
		accepted = self.accepted_weight_kg or 0.0
		rejected = self.rejected_weight_kg or 0.0
		received = self.received_weight_kg or 0.0
		if accepted + rejected > received:
			frappe.throw(_("Accepted + Rejected weight cannot exceed Received weight."))
		consumed = self.consumed_weight_kg or 0.0
		returned = self.returned_scrap_kg or 0.0
		self.remaining_balance_kg = max(0.0, accepted - consumed - returned)
