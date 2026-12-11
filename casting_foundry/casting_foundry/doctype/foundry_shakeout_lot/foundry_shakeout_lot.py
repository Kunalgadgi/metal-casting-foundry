from frappe.model.document import Document


class FoundryShakeoutLot(Document):
	def validate(self):
		if not self.casting_lot_number and self.heat:
			ref = self.work_order or self.sales_order or self.pouring_entry
			self.casting_lot_number = f"{self.heat}-{ref}"
		self.total_cast_qty = (self.pending_old_qty or 0) + (self.day_cast_qty or 0) + (self.night_cast_qty or 0)
		self.pending_cf_qty = self.total_cast_qty - (self.received_qty or 0)
		self.total_rejection_qty = (self.pouring_rejection_qty or 0) + (self.shot_blast_rejection_qty or 0)
