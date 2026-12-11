frappe.ui.form.on("Sales Invoice", {
	refresh(frm) {
		if (frm.doc.docstatus === 0 && frm.doc.items && frm.doc.items.length) {
			const so = frm.doc.items.find((r) => r.sales_order)?.sales_order;
			if (!so) return;
			frm.add_custom_button(__("Fetch Foundry Adjustments"), () => {
				frappe.call({
					method: "casting_foundry.api.foundry_hooks.get_invoice_foundry_adjustments",
					args: { sales_order: so },
					callback(r) {
						if (!r.message) return;
						const { pattern_recovery_cost, customer_metal_credit } = r.message;
						frappe.msgprint(
							__("Sales Order {0}: Pattern Recovery Cost = {1}, Customer Metal Credit = {2}", [
								so,
								format_currency(pattern_recovery_cost),
								format_currency(customer_metal_credit),
							])
						);
					},
				});
			});
		}
	},
});
