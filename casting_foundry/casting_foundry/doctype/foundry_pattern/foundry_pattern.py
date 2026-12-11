from frappe.model.document import Document


class FoundryPattern(Document):
	def validate(self):
		if self.receiving_qty is not None or self.return_qty is not None:
			self.balance_qty = (self.receiving_qty or 0.0) - (self.return_qty or 0.0)
