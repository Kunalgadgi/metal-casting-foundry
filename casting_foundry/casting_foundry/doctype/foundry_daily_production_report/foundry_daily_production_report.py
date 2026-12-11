from frappe.model.document import Document


class FoundryDailyProductionReport(Document):
	def validate(self):
		self.total_pcs = sum((row.total_pcs or 0) for row in (self.items or []))
		self.total_kgs = sum((row.total_wt_kg or 0.0) for row in (self.items or []))
