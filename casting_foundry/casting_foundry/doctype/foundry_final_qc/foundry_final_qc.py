import frappe
from frappe import _
from frappe.model.document import Document


class FoundryFinalQC(Document):
	def validate(self):
		if (self.approved_qty or 0) + (self.rejected_qty or 0) > (self.qty_offered or 0):
			frappe.throw(_("Approved + Rejected Qty cannot exceed Qty Offered."))

		if self.ready_for_packing and (
			self.dimensional_inspection == "Fail"
			or self.visual_qc == "Fail"
			or self.qtm_status == "Fail"
			or self.load_test_status == "Fail"
			or not self.marking_verified
			or not self.quantity_verified
		):
			frappe.throw(_("Cannot mark Ready for Packing when mandatory QC checks have failed or are unverified."))

		if self.ready_for_packing and self.casting_lot:
			failed_load = frappe.db.exists(
				"Foundry Load Test",
				{"casting_lot": self.casting_lot, "docstatus": 1, "result": "Rejected"},
			)
			if failed_load:
				passed_load = frappe.db.exists(
					"Foundry Load Test",
					{"casting_lot": self.casting_lot, "docstatus": 1, "result": "Approved"},
				)
				if not passed_load:
					frappe.throw(
						_("Casting Lot {0} is blocked by rejected Load Test {1}.").format(
							self.casting_lot, failed_load
						)
					)

		self.total_uf_cast = (self.old_uf_stock or 0) + (self.casting_recd_uf or 0)
		self.net_good_cast = self.total_uf_cast - (self.finishing_rejection or 0)
		self.unfinished_stock = self.net_good_cast - (self.finish_done_qty or 0)
		self.finish_stock_in_hand = (self.old_finish_stock or 0) + (self.finish_done_qty or 0) - (self.despatch_qty or 0)
		self.total_stock_fin_uf = self.unfinished_stock + self.finish_stock_in_hand
