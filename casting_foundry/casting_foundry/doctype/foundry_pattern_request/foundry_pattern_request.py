import frappe
from frappe.model.document import Document


class FoundryPatternRequest(Document):
	def on_submit(self):
		if self.qc_status == "Approved" and not self.created_pattern:
			pattern_code = f"PAT-{self.item}-{self.marking or 'STD'}"
			if not frappe.db.exists("Foundry Pattern", pattern_code):
				pattern = frappe.get_doc({
					"doctype": "Foundry Pattern",
					"pattern_code": pattern_code,
					"pattern_name": f"{self.item} ({self.marking or 'Standard'})",
					"item": self.item,
					"marking": self.marking,
					"customer": self.customer,
					"status": "Reserved" if self.sales_order else "Available",
					"reserved_sales_order": self.sales_order,
					"manufacturing_cost": self.manufacturing_cost,
				})
				pattern.insert(ignore_permissions=True)
				self.db_set("created_pattern", pattern.name)
			else:
				frappe.db.set_value("Foundry Pattern", pattern_code, {
					"status": "Reserved" if self.sales_order else "Available",
					"reserved_sales_order": self.sales_order,
				})
				self.db_set("created_pattern", pattern_code)
