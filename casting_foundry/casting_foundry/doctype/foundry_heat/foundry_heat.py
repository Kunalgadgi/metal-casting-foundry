import frappe
from frappe.model.document import Document


class FoundryHeat(Document):
	def validate(self):
		if not self.planned_charge_kg:
			self.planned_charge_kg = frappe.db.get_single_value("Foundry Settings", "default_furnace_capacity_kg") or 1000.0
		total_charge = sum((row.actual_weighed_kg or 0.0) for row in (self.charge_items or []))
		self.actual_charge_kg = total_charge
		molten = self.actual_molten_metal_kg or 0.0
		if total_charge > 0 and molten > 0:
			self.slag_spill_loss_kg = max(0.0, total_charge - molten)
			self.metal_yield_pct = (molten / total_charge) * 100.0
