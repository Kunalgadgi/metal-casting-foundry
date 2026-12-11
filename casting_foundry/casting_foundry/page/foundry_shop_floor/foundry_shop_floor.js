frappe.pages["foundry-shop-floor"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: "Shop Floor Process Wizard",
		single_column: true,
	});

	const STEPS = [
		{ num: 1, title: "Melt", refKey: "heat", fields: [
			{ name: "furnace", label: "Furnace", type: "text", reqd: 1, def: "IF-1 (1T)" },
			{ name: "metal_grade", label: "Metal Grade", type: "text", reqd: 1, def: "SG-400" },
			{ name: "charge_kg", label: "Charge Weight (KG)", type: "number", reqd: 1, defKey: "default_furnace_capacity_kg" },
			{ name: "molten_kg", label: "Actual Molten Metal (KG)", type: "number", reqd: 1, def: 910 },
			{ name: "metal_temperature_c", label: "Metal Temp (°C)", type: "number", def: 1410 },
			{ name: "power_kwh", label: "Power (kWh)", type: "number", def: 580 },
		]},
		{ num: 2, title: "Sand", refKey: "sand_batch", fields: [
			{ name: "sand_type", label: "Sand Type", type: "select", options: ["Green Sand", "Resin Sand", "CO2 Sand", "No-Bake Sand"], reqd: 1, def: "Green Sand" },
			{ name: "new_sand_kg", label: "New Sand (KG)", type: "number", reqd: 1, def: 120 },
			{ name: "reclaimed_sand_kg", label: "Reclaimed Sand (KG)", type: "number", def: 220 },
			{ name: "moisture_pct", label: "Moisture %", type: "number", reqd: 1, def: 3.4 },
			{ name: "gcs", label: "GCS", type: "number", reqd: 1, def: 1150 },
			{ name: "sand_qc_status", label: "Sand QC Status", type: "select", options: ["Approved", "Pending", "Rejected"], def: "Approved" },
		]},
		{ num: 3, title: "Mould & Pour", refKey: "pouring", fields: [
			{ name: "moulding_method", label: "Moulding Method", type: "select", options: ["Machine Moulding", "Manual Moulding"], def: "Machine Moulding" },
			{ name: "mould_quantity", label: "Mould Quantity", type: "number", reqd: 1, def: 20 },
			{ name: "pour_weight_kg", label: "Pour Weight (KG)", type: "number", reqd: 1, def: 880 },
			{ name: "pour_temperature_c", label: "Pour Temp (°C)", type: "number", def: 1385 },
			{ name: "good_castings", label: "Shakeout Good PCS", type: "number", reqd: 1, def: 19 },
			{ name: "shakeout_rejected", label: "Shakeout Rejected PCS", type: "number", def: 1 },
		]},
		{ num: 4, title: "Shot Blast", refKey: "shot_blast", fields: [
			{ name: "sb_machine", label: "Shot Blast Machine", type: "text", def: "SB-01" },
			{ name: "sb_input_qty", label: "Input PCS", type: "number", reqd: 1, def: 19 },
			{ name: "sb_accepted_qty", label: "Accepted PCS", type: "number", reqd: 1, def: 19 },
			{ name: "sb_rejected_qty", label: "Rejected PCS", type: "number", def: 0 },
		]},
		{ num: 5, title: "Finish", refKey: "finish_op", fields: [
			{ name: "fin_machine", label: "Grinding Station", type: "text", def: "GRIND-01" },
			{ name: "fin_input_qty", label: "Input PCS", type: "number", reqd: 1, def: 19 },
			{ name: "fin_accepted_qty", label: "Accepted PCS", type: "number", reqd: 1, def: 18 },
			{ name: "fin_rejected_qty", label: "Rejected PCS", type: "number", def: 1 },
			{ name: "rate_basis", label: "Labour Rate Basis", type: "select", options: ["Piece Rate", "Hourly Wage", "Weight-Based Rate", "Daily Wage", "Contractor Rate"], reqd: 1, def: "Piece Rate" },
			{ name: "labour_rate", label: "Approved Labour Rate (₹)", type: "number", reqd: 1, defKey: "default_piece_rate" },
		]},
		{ num: 6, title: "Inspect", refKey: "inspect_op", fields: [
			{ name: "ins_input_qty", label: "Inspection Input PCS", type: "number", reqd: 1, def: 18 },
			{ name: "ins_accepted_qty", label: "Inspection Accepted PCS", type: "number", reqd: 1, def: 18 },
			{ name: "ins_rejected_qty", label: "Inspection Rejected PCS", type: "number", def: 0 },
		]},
		{ num: 7, title: "Load Test", refKey: "load_test", fields: [
			{ name: "sample_id", label: "Sample ID", type: "text", def: "SAMPLE-01" },
			{ name: "test_machine", label: "UTM Machine", type: "text", def: "UTM-400KN" },
			{ name: "actual_load_kn", label: "Actual Load (kN)", type: "number", reqd: 1, def: 400 },
			{ name: "actual_hold_seconds", label: "Hold Seconds", type: "number", reqd: 1, def: 60 },
			{ name: "deflection_mm", label: "Deflection (mm)", type: "number", def: 0.45 },
			{ name: "load_result", label: "Load Test Result", type: "select", options: ["Approved", "Rejected", "Pending"], reqd: 1, def: "Approved" },
		]},
		{ num: 8, title: "Rejections", refKey: "final_qc", fields: [
			{ name: "final_qty_offered", label: "Final Qty Offered", type: "number", reqd: 1, def: 18 },
			{ name: "final_approved_qty", label: "Final Approved Good PCS", type: "number", reqd: 1, def: 17 },
			{ name: "final_rejected_qty", label: "Final Rejected PCS", type: "number", def: 1 },
		]},
	];

	let ctx = {};
	let currentStep = 1;
	let maxUnlocked = 1;
	let docState = {};
	const savedValues = {};

	$(`
		<div class="edcon-sf-wrap">
			<div class="edcon-sf-topbar">
				<div class="edcon-sf-company-badge" id="sf-company-badge">Loading company...</div>
				<div class="edcon-sf-actions">
					<button class="sf-pill-btn sf-pill-light" id="btn-mould-insp">Mould Inspection</button>
					<button class="sf-pill-btn sf-pill-dark" id="btn-rec-pour">Record Pouring</button>
					<button class="sf-pill-btn sf-pill-light" id="btn-close-heat">Close Heat</button>
					<button class="sf-pill-btn sf-pill-light" id="btn-3d-view">View 3D</button>
					<button class="sf-pill-btn sf-pill-light" id="btn-prev-step" title="Previous Step">&lsaquo;</button>
					<button class="sf-pill-btn sf-pill-light" id="btn-next-step" title="Next Step">&rsaquo;</button>
					<button class="sf-pill-btn sf-pill-dark" id="btn-save-step">Save</button>
				</div>
			</div>

			<div class="edcon-sf-stepper" id="sf-stepper"></div>

			<div class="edcon-sf-progress-meta" id="sf-progress-meta"></div>

			<div class="edcon-sf-card" id="sf-step-card"></div>
		</div>
	`).appendTo(page.body);

	function renderStepper() {
		const $bar = $("#sf-stepper").empty();
		$bar.append('<span class="sf-bar-label">Shop Floor</span>');
		STEPS.forEach((s, idx) => {
			const isActive = s.num === currentStep;
			const isDone = s.num < maxUnlocked || Boolean(docState[s.refKey]);
			const isLocked = s.num > maxUnlocked;
			const refText = docState[s.refKey] ? ` <span class="sf-ref">${docState[s.refKey].slice(-5)}</span>` : "";
			const check = isDone && !isActive ? " ✓" : "";
			const cls = isActive ? "sf-step-pill active" : isLocked ? "sf-step-pill locked" : "sf-step-pill";
			const $pill = $(`<button type="button" class="${cls}" ${isLocked ? "disabled" : ""}><b>${s.num}</b> ${s.title}${refText}${check}</button>`);
			$pill.on("click", () => {
				if (!isLocked) {
					collectCurrentStep();
					currentStep = s.num;
					renderAll();
				}
			});
			$bar.append($pill);
			if (idx < STEPS.length - 1) {
				$bar.append('<span class="sf-sep">&rsaquo;</span>');
			}
		});
	}

	function collectCurrentStep() {
		const stepDef = STEPS[currentStep - 1];
		const vals = savedValues[currentStep] || {};
		stepDef.fields.forEach((f) => {
			const $el = $(`#sf-field-${f.name}`);
			if ($el.length) vals[f.name] = $el.val();
		});
		savedValues[currentStep] = vals;
		return vals;
	}

	function renderStepCard() {
		const stepDef = STEPS[currentStep - 1];
		const vals = savedValues[currentStep] || {};
		const pct = Math.round((currentStep / STEPS.length) * 100);
		$("#sf-progress-meta").html(
			`<span><b>Step ${currentStep} of ${STEPS.length}:</b> ${stepDef.title}</span><span>${pct}% Complete</span>`
		);

		const $card = $("#sf-step-card").empty();
		$card.append(`<h4 style="margin:0 0 14px 0;font-weight:700;color:#111827;">Step ${stepDef.num}: ${stepDef.title}</h4>`);

		const $grid = $('<div class="edcon-sf-grid"></div>');
		stepDef.fields.forEach((f) => {
			let v = vals[f.name];
			if (v === undefined) {
				v = f.defKey && ctx.settings ? ctx.settings[f.defKey] : f.def ?? "";
			}
			const reqMark = f.reqd ? ' <span style="color:#ef4444;">*</span>' : "";
			let inputHtml = "";
			if (f.type === "select") {
				const opts = (f.options || []).map((o) => `<option value="${o}" ${o === v ? "selected" : ""}>${o}</option>`).join("");
				inputHtml = `<select id="sf-field-${f.name}" class="form-control">${opts}</select>`;
			} else {
				inputHtml = `<input id="sf-field-${f.name}" type="${f.type}" step="any" class="form-control" value="${v}" />`;
			}
			$grid.append(`<div class="edcon-sf-field"><label>${f.label}${reqMark}</label>${inputHtml}</div>`);
		});
		$card.append($grid);

		if (currentStep === 8 && docState.final_qc) {
			$card.append(`
				<div style="margin-top:16px;padding:14px;background:#ecfdf5;border:1px solid #10b981;border-radius:8px;color:#065f46;">
					<b>All 8 Shop Floor Steps Completed!</b><br>
					Heat: <b>${docState.heat || "-"}</b> &bull;
					Sand Batch: <b>${docState.sand_batch || "-"}</b> &bull;
					Shakeout Lot: <b>${docState.shakeout_lot || "-"}</b> &bull;
					Labour Payout: <b>₹${docState.labour_amount || 0}</b> &bull;
					Final QC: <b>${docState.final_qc}</b>
				</div>
			`);
		}

		const $footer = $(`
			<div style="display:flex;justify-content:space-between;align-items:center;margin-top:20px;padding-top:14px;border-top:1px solid #e2e8f0;">
				<button type="button" class="sf-pill-btn sf-pill-light" id="card-prev-btn" ${currentStep === 1 ? "disabled" : ""}>&lsaquo; Previous Step</button>
				<button type="button" class="sf-pill-btn sf-pill-dark" id="card-save-btn">${currentStep === 8 ? "Complete & Save Final Step" : "Save & Next Step &rsaquo;"}</button>
			</div>
		`);
		$card.append($footer);
		$("#card-prev-btn").on("click", () => {
			if (currentStep > 1) {
				collectCurrentStep();
				currentStep -= 1;
				renderAll();
			}
		});
		$("#card-save-btn").on("click", saveAndAdvance);
	}

	function saveAndAdvance() {
		const stepDef = STEPS[currentStep - 1];
		const payload = collectCurrentStep();
		for (const f of stepDef.fields) {
			if (f.reqd && (payload[f.name] === "" || payload[f.name] === null || payload[f.name] === undefined)) {
				frappe.msgprint({ title: __("Validation Error"), message: __("{0} is required.", [f.label]), indicator: "red" });
				return;
			}
		}

		frappe.call({
			method: "casting_foundry.casting_foundry.page.foundry_shop_floor.foundry_shop_floor.save_shop_floor_step",
			args: { step_num: currentStep, payload, state: docState },
			freeze: true,
			callback(r) {
				if (r.message && r.message.state) {
					docState = r.message.state;
					frappe.show_alert({ message: __("Step {0} saved!", [currentStep]), indicator: "green" });
					if (currentStep < STEPS.length) {
						currentStep += 1;
						maxUnlocked = Math.max(maxUnlocked, currentStep);
					}
					renderAll();
				}
			},
		});
	}

	function renderAll() {
		renderStepper();
		renderStepCard();
	}

	// Top bar pill bindings matching Reference Image 1
	$("#btn-save-step").on("click", saveAndAdvance);
	$("#btn-prev-step").on("click", () => {
		if (currentStep > 1) {
			collectCurrentStep();
			currentStep -= 1;
			renderAll();
		}
	});
	$("#btn-next-step").on("click", () => {
		if (currentStep < maxUnlocked) {
			collectCurrentStep();
			currentStep += 1;
			renderAll();
		}
	});
	$("#btn-mould-insp").on("click", () => {
		if (maxUnlocked >= 3) { currentStep = 3; renderAll(); }
		else frappe.set_route("List", "Foundry Moulding");
	});
	$("#btn-rec-pour").on("click", () => {
		if (maxUnlocked >= 3) { currentStep = 3; renderAll(); }
		else frappe.set_route("List", "Foundry Pouring Entry");
	});
	$("#btn-close-heat").on("click", () => frappe.set_route("List", "Foundry Heat"));
	$("#btn-3d-view").on("click", () => frappe.set_route("foundry-control-tower"));

	frappe.call({
		method: "casting_foundry.casting_foundry.page.foundry_shop_floor.foundry_shop_floor.get_shop_floor_context",
		callback(r) {
			ctx = r.message || {};
			$("#sf-company-badge").html(`Company: <b>${ctx.company || "EDCons (MKS) Castings Pvt. Ltd."}</b>`);
			renderAll();
		},
	});
};
