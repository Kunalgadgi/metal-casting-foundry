frappe.ui.form.on("Foundry Heat", {
	refresh(frm) {
		frm.add_custom_button(__("Mould Inspection"), () => {
			frappe.set_route("List", "Foundry Moulding");
		});
		const $pourBtn = frm.add_custom_button(__("Record Pouring"), () => {
			frappe.new_doc("Foundry Pouring Entry", { heat: frm.doc.name });
		});
		$pourBtn.css({ background: "#111827", color: "#ffffff", "border-color": "#111827" });

		if (frm.doc.docstatus === 1 && frm.doc.status !== "Closed") {
			frm.add_custom_button(__("Close Heat"), () => {
				frappe.call({
					method: "casting_foundry.api.foundry_hooks.close_heat",
					args: { heat_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frappe.show_alert({ message: __("Heat {0} closed.", [frm.doc.name]), indicator: "green" });
							frm.reload_doc();
						}
					},
				});
			});
		}

		// Render Shop Floor Stepper Bar on Foundry Heat form matching reference layout
		if (frm.fields_dict && frm.$wrapper) {
			frm.$wrapper.find(".edcon-heat-stepper").remove();
			const pills = [
				{ n: 1, t: "Melt", active: true, route: ["List", "Foundry Heat"] },
				{ n: 2, t: "Sand", active: false, route: ["List", "Foundry Sand Batch"] },
				{ n: 3, t: "Mould & Pour", active: false, route: ["List", "Foundry Pouring Entry"] },
				{ n: 4, t: "Shot Blast", active: false, route: ["List", "Foundry Operation Entry"] },
				{ n: 5, t: "Finish", active: false, route: ["List", "Foundry Labour Entry"] },
				{ n: 6, t: "Inspect", active: false, route: ["List", "Foundry Final QC"] },
				{ n: 7, t: "Load Test", active: false, route: ["List", "Foundry Load Test"] },
				{ n: 8, t: "Rejections", active: false, route: ["foundry-shop-floor"] },
			];
			const $bar = $('<div class="edcon-sf-stepper edcon-heat-stepper" style="margin:8px 0 12px 0;"></div>');
			$bar.append('<span class="sf-bar-label">Shop Floor</span>');
			pills.forEach((p, i) => {
				const $btn = $(`<button type="button" class="sf-step-pill ${p.active ? "active" : ""}"><b>${p.n}</b> ${p.t}</button>`);
				$btn.on("click", () => frappe.set_route(...p.route));
				$bar.append($btn);
				if (i < pills.length - 1) $bar.append('<span class="sf-sep">&rsaquo;</span>');
			});
			frm.$wrapper.find(".form-layout").prepend($bar);
		}
	},
});
