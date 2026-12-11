import frappe
from frappe import _
from frappe.model.document import Document


class FoundrySettings(Document):
	def validate(self):
		rate_fields = [
			"default_furnace_capacity_kg",
			"default_piece_rate",
			"default_hourly_rate",
			"default_weight_rate",
			"default_daily_wage",
			"default_contractor_rate",
			"default_melting_power_rate",
			"default_sand_cost_per_kg",
		]
		for field in rate_fields:
			val = self.get(field)
			if val is None or val <= 0:
				frappe.throw(_("{0} must be greater than zero.").format(self.meta.get_label(field)))
