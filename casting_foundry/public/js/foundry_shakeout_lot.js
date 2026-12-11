frappe.ui.form.on("Foundry Shakeout Lot", {
	refresh(frm) {
		if (!frm.is_new()) {
			frm.add_custom_button(__("Print Lot Tag"), () => {
				frappe.set_route("print", frm.doctype, frm.doc.name, "Foundry Shakeout Lot Tag");
			});
		}
	},
});
