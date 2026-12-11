from frappe.model.document import Document


class FoundrySandBatch(Document):
	def validate(self):
		self.total_prepared_sand_kg = (
			(self.new_sand_kg or 0.0)
			+ (self.reclaimed_sand_kg or 0.0)
			+ (self.silica_sand_kg or 0.0)
			+ (self.additives_kg or 0.0)
			+ (self.water_kg or 0.0)
		)
