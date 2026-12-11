from frappe.model.document import Document


class FoundryMeterReading(Document):
	def validate(self):
		if self.previous_kwh is not None and self.kwh_reading is not None:
			diff = (self.kwh_reading or 0.0) - (self.previous_kwh or 0.0)
			self.consumed_kwh = diff * 1000.0 if self.meter_type == "Furnace VCB" else diff
		total_mt = ((self.heats_400kg or 0) * 0.4) + ((self.heats_1000kg or 0) * 1.0)
		if total_mt > 0 and self.consumed_kwh:
			self.avg_per_mt = self.consumed_kwh / total_mt
