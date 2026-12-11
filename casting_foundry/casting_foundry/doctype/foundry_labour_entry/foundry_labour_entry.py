from frappe.model.document import Document


class FoundryLabourEntry(Document):
	def validate(self):
		rate = self.approved_rate or 0.0
		if self.rate_basis == "Piece Rate":
			self.total_amount = (self.accepted_pcs or 0) * rate
		elif self.rate_basis == "Hourly Wage":
			self.total_amount = (self.hours or 0.0) * rate
		elif self.rate_basis == "Weight-Based Rate":
			self.total_amount = (self.weight_kg or 0.0) * rate
		else:
			self.total_amount = rate
