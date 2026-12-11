import frappe
from frappe import _
from frappe.model.document import Document


class FoundryMoulding(Document):
	def validate(self):
		if (self.moulds_inspected or 0) > (self.mould_quantity or 0):
			frappe.throw(_("Moulds Inspected cannot exceed Mould Quantity."))
