frappe.pages["foundry-control-tower"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: "Smart Foundry Control Tower",
		single_column: true,
	});

	$(`
		<div class="foundry-tower" style="padding: 16px;">
			<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;">
				<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
					<label style="font-size:12px;color:#cbd5e1;font-weight:600;">Order-Wise View:</label>
					<select id="foundry-order-select" style="background:#1e293b;color:#f8fafc;border:1px solid #475569;border-radius:6px;padding:6px 10px;font-size:12px;min-width:240px;">
						<option value="">All Sales Orders (Plant-Wide)</option>
					</select>
					<button id="foundry-tour-btn" class="btn btn-xs btn-primary" style="background:#f97316;border-color:#f97316;">
						▶ Play Step-by-Step Making View
					</button>
					<button id="foundry-reset-cam" class="btn btn-xs btn-default">Reset View</button>
				</div>
				<div id="foundry-pending-tasks" style="display:flex;flex-wrap:wrap;gap:6px;"></div>
			</div>

			<div id="foundry-kpis" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:12px;"></div>

			<div id="foundry-stepper" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:8px;margin-bottom:12px;"></div>

			<div id="foundry-3d-wrap" style="width:100%;height:520px;background:linear-gradient(135deg,#0f172a 0%,#1e293b 100%);border-radius:12px;position:relative;overflow:hidden;border:1px solid #334155;">
				<div id="foundry-3d-canvas" style="width:100%;height:100%;"></div>
				<div id="foundry-3d-labels" style="position:absolute;inset:0;pointer-events:none;"></div>
				<div id="foundry-stage-banner" style="position:absolute;top:12px;left:12px;background:rgba(15,23,42,0.88);color:#f8fafc;padding:8px 14px;border-radius:8px;font-size:12px;border-left:4px solid #f97316;display:none;z-index:10;"></div>
				<div id="foundry-tooltip" style="position:absolute;display:none;background:rgba(15,23,42,0.92);color:#f8fafc;padding:6px 10px;border-radius:6px;font-size:12px;border:1px solid #f97316;pointer-events:none;z-index:10;"></div>
			</div>
		</div>
	`).appendTo(page.body);

	let latestData = {};
	let selectedOrder = "";
	let activeFocusStep = null;
	let tourTimer = null;
	const clickables = [];
	const labels3D = [];
	let setFocusTarget = null;

	const zoneCoords = {
		rm: { x: -9.5, z: -4.5 },
		sand: { x: -4.0, z: -5.2 },
		furnace: { x: 0.8, z: -2.5 },
		pouring: { x: -1.3, z: -0.8 },
		shakeout: { x: 3.5, z: 1.8 },
		finishing: { x: 5.4, z: 0.8 },
		qc: { x: 8.2, z: 2.8 },
		packing: { x: 10.5, z: -1.2 },
	};

	function renderOrderDropdown(orders) {
		const $sel = $("#foundry-order-select");
		const prev = selectedOrder;
		$sel.empty().append('<option value="">All Sales Orders (Plant-Wide)</option>');
		(orders || []).forEach((o) => {
			$sel.append(`<option value="${o.name}">${o.name} — ${o.customer} (${o.status})</option>`);
		});
		$sel.val(prev);
	}

	function renderKPIs(data) {
		latestData = data;
		const cards = [
			{ label: "Active Heats", value: data.active_heats, route: ["List", "Foundry Heat"], color: "#f97316" },
			{ label: "Pending RM QC", value: data.pending_rm_qc, route: ["List", "Foundry Raw Material QC"], color: "#eab308" },
			{ label: "Pending Test Bars", value: data.pending_test_bars, route: ["List", "Foundry Test Bar QC"], color: "#ef4444" },
			{ label: "Work Orders", value: data.running_work_orders, route: ["List", "Work Order"], color: "#3b82f6" },
			{ label: "Pouring Entries", value: data.pouring_entries, route: ["List", "Foundry Pouring Entry"], color: "#ec4899" },
			{ label: "Casting Lots", value: data.casting_lots, route: ["List", "Foundry Shakeout Lot"], color: "#14b8a6" },
			{ label: "Final QC Ready", value: data.final_qc_ready, route: ["List", "Foundry Final QC"], color: "#22c55e" },
			{ label: "Packed Lots", value: data.packed_entries, route: ["List", "Foundry Packing Entry"], color: "#8b5cf6" },
		];
		const $kpis = $("#foundry-kpis").empty();
		cards.forEach((c) => {
			const $card = $(`
				<div style="background:#1e293b;color:#f8fafc;padding:10px 12px;border-radius:8px;border-left:4px solid ${c.color};cursor:pointer;">
					<div style="font-size:11px;color:#94a3b8;">${c.label}</div>
					<div style="font-size:20px;font-weight:700;margin-top:2px;">${c.value || 0}</div>
				</div>
			`);
			$card.on("click", () => frappe.set_route(...c.route));
			$kpis.append($card);
		});
	}

	function focusStep(stepObj) {
		activeFocusStep = stepObj;
		const coords = zoneCoords[stepObj.zone] || { x: 0, z: 0 };
		if (setFocusTarget) setFocusTarget(coords.x, coords.z);
		$("#foundry-stage-banner")
			.html(`<b>${stepObj.title}</b><br><span style="color:#cbd5e1;">${stepObj.detail}</span>`)
			.show();
		renderStepper(latestData.steps || []);
	}

	function renderStepper(steps) {
		const $stepper = $("#foundry-stepper").empty();
		(steps || []).forEach((s) => {
			const isActive = activeFocusStep && activeFocusStep.step === s.step;
			const bg = isActive ? "#7c2d12" : s.done ? "#064e3b" : "#1e293b";
			const border = isActive ? "#f97316" : s.done ? "#22c55e" : "#475569";
			const badge = s.done ? "✓" : "•";
			const $step = $(`
				<div style="background:${bg};border:1px solid ${border};border-radius:8px;padding:8px 10px;cursor:pointer;color:#f8fafc;">
					<div style="font-size:11px;font-weight:700;display:flex;justify-content:space-between;">
						<span>${s.title}</span><span>${badge}</span>
					</div>
					<div style="font-size:11px;color:#cbd5e1;margin-top:3px;">${s.detail}</div>
				</div>
			`);
			$step.on("click", () => {
				if (tourTimer) {
					clearInterval(tourTimer);
					tourTimer = null;
					$("#foundry-tour-btn").text("▶ Play Step-by-Step Making View");
				}
				focusStep(s);
			});
			$stepper.append($step);
		});
	}

	function renderPendingTasks(tasks) {
		const pills = [
			{ label: "Pattern Req", count: tasks.pending_pattern_requests, route: ["List", "Foundry Pattern Request"] },
			{ label: "Sand QC", count: tasks.pending_sand_qc, route: ["List", "Foundry Sand Batch"] },
			{ label: "Mould QC", count: tasks.pending_mould_qc, route: ["List", "Foundry Moulding"] },
			{ label: "Unpaid Labour", count: tasks.unpaid_labour_entries, route: ["List", "Foundry Labour Entry"] },
		];
		const $bar = $("#foundry-pending-tasks").empty();
		pills.forEach((p) => {
			const $pill = $(`<span style="background:#334155;color:#f8fafc;padding:4px 10px;border-radius:999px;font-size:11px;cursor:pointer;">${p.label}: <b>${p.count || 0}</b></span>`);
			$pill.on("click", () => frappe.set_route(...p.route));
			$bar.append($pill);
		});
	}

	function render2DFallback(container) {
		container.innerHTML = `<div style="padding:28px;color:#cbd5e1;text-align:center;">
			<h4 style="color:#f97316;margin-bottom:8px;">2D Smart Foundry Floor (WebGL Fallback)</h4>
			<p>3D WebGL is unavailable in this browser. Click any Step or KPI card above to inspect the live order flow.</p>
		</div>`;
	}

	function init3DScene() {
		const container = document.getElementById("foundry-3d-canvas");
		if (!window.THREE) {
			const script = document.createElement("script");
			script.src = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js";
			script.onload = () => buildIsometricFoundry(container);
			script.onerror = () => render2DFallback(container);
			document.head.appendChild(script);
		} else {
			buildIsometricFoundry(container);
		}
	}

	function buildIsometricFoundry(container) {
		try {
			const width = container.clientWidth || 960;
			const height = container.clientHeight || 520;

			const scene = new THREE.Scene();
			scene.background = new THREE.Color(0xe2e8f0);

			const aspect = width / height;
			const d = 14;
			const camera = new THREE.OrthographicCamera(-d * aspect, d * aspect, d, -d, 0.1, 200);
			let camAngle = Math.PI / 4;
			let camPitch = 0.62;
			let camZoom = 1.0;
			let lookTarget = new THREE.Vector3(0, 1.0, 0);
			let desiredLook = new THREE.Vector3(0, 1.0, 0);

			setFocusTarget = (x, z) => {
				desiredLook.set(x * 0.55, 1.0, z * 0.55);
				camZoom = 1.28;
			};

			$("#foundry-reset-cam").on("click", () => {
				activeFocusStep = null;
				desiredLook.set(0, 1.0, 0);
				camAngle = Math.PI / 4;
				camPitch = 0.62;
				camZoom = 1.0;
				$("#foundry-stage-banner").hide();
				renderStepper(latestData.steps || []);
			});

			function updateCamera() {
				const radius = 38;
				camera.position.set(
					lookTarget.x + radius * Math.cos(camAngle) * Math.cos(camPitch),
					lookTarget.y + radius * Math.sin(camPitch),
					lookTarget.z + radius * Math.sin(camAngle) * Math.cos(camPitch)
				);
				camera.zoom = camZoom;
				camera.updateProjectionMatrix();
				camera.lookAt(lookTarget);
			}
			updateCamera();

			const renderer = new THREE.WebGLRenderer({ antialias: true });
			renderer.setSize(width, height);
			renderer.shadowMap.enabled = true;
			renderer.shadowMap.type = THREE.PCFSoftShadowMap;
			container.innerHTML = "";
			container.appendChild(renderer.domElement);

			scene.add(new THREE.AmbientLight(0xffffff, 0.72));
			const sun = new THREE.DirectionalLight(0xfffbeb, 0.85);
			sun.position.set(18, 28, 16);
			sun.castShadow = true;
			sun.shadow.mapSize.set(2048, 2048);
			scene.add(sun);

			const furnaceLight = new THREE.PointLight(0xff6b00, 1.5, 16);
			furnaceLight.position.set(0, 4.5, -2.5);
			scene.add(furnaceLight);

			const matFloor = new THREE.MeshStandardMaterial({ color: 0x948c82, roughness: 0.9 });
			const matWall = new THREE.MeshStandardMaterial({ color: 0xb8b2a6, roughness: 0.85 });
			const matSteel = new THREE.MeshStandardMaterial({ color: 0x64748b, metalness: 0.5, roughness: 0.4 });
			const matDarkSteel = new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.6, roughness: 0.45 });
			const matYellow = new THREE.MeshStandardMaterial({ color: 0xeab308, metalness: 0.25, roughness: 0.4 });
			const matSand = new THREE.MeshStandardMaterial({ color: 0xd6b88d, roughness: 0.95 });
			const matIngot = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, metalness: 0.7, roughness: 0.3 });
			const matMolten = new THREE.MeshStandardMaterial({ color: 0xff7300, emissive: 0xff5500, emissiveIntensity: 1.4, roughness: 0.2 });
			const matMould = new THREE.MeshStandardMaterial({ color: 0xd6ccc2, roughness: 0.85 });
			const matRust = new THREE.MeshStandardMaterial({ color: 0x9a4d34, roughness: 0.7 });

			// Selection spotlight ring
			const focusRing = new THREE.Mesh(
				new THREE.RingGeometry(1.8, 2.2, 32),
				new THREE.MeshBasicMaterial({ color: 0xf97316, side: THREE.DoubleSide })
			);
			focusRing.rotation.x = -Math.PI / 2;
			focusRing.position.set(0, 0.05, 0);
			focusRing.visible = false;
			scene.add(focusRing);

			function registerZone(mesh, title, route, statKey) {
				mesh.userData = { title, route, statKey };
				clickables.push(mesh);
			}

			function addZoneLabel(text, x, y, z, route) {
				const el = document.createElement("div");
				el.style.cssText =
					"position:absolute;transform:translate(-50%,-50%);background:rgba(255,255,255,0.92);color:#0f172a;padding:3px 8px;border-radius:4px;font-size:10px;font-weight:700;letter-spacing:0.4px;border:1px solid #cbd5e1;white-space:nowrap;box-shadow:0 2px 6px rgba(0,0,0,0.15);pointer-events:auto;cursor:pointer;";
				el.textContent = text;
				el.onclick = () => frappe.set_route(...route);
				document.getElementById("foundry-3d-labels").appendChild(el);
				labels3D.push({ el, pos: new THREE.Vector3(x, y, z) });
			}

			// Bay structure
			const floor = new THREE.Mesh(new THREE.BoxGeometry(26, 0.6, 15), matFloor);
			floor.position.set(0, -0.3, 0);
			floor.receiveShadow = true;
			scene.add(floor);

			const wallBack = new THREE.Mesh(new THREE.BoxGeometry(26, 7.5, 0.4), matWall);
			wallBack.position.set(0, 3.75, -7.5);
			scene.add(wallBack);

			const wallLeft = new THREE.Mesh(new THREE.BoxGeometry(0.4, 7.5, 15), matWall);
			wallLeft.position.set(-13, 3.75, 0);
			scene.add(wallLeft);

			for (let x = -11; x <= 11; x += 4.4) {
				const truss = new THREE.Mesh(new THREE.BoxGeometry(0.35, 1.0, 2.5), matRust);
				truss.position.set(x, 7.2, -6.2);
				scene.add(truss);
			}
			const exhaustDuct = new THREE.Mesh(new THREE.BoxGeometry(22, 0.7, 0.7), matSteel);
			exhaustDuct.position.set(1, 6.2, -6.7);
			scene.add(exhaustDuct);

			// RM & Ingots
			const rmGroup = new THREE.Group();
			rmGroup.position.set(-9.5, 0, -4.5);
			for (let i = 0; i < 2; i++) {
				const bin = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.2, 1.6), matDarkSteel);
				bin.position.set(i * 2.7 - 1.3, 0.6, 0);
				bin.castShadow = true;
				rmGroup.add(bin);
				registerZone(bin, "Raw Material Store", ["List", "Foundry Raw Material QC"], "pending_rm_qc");
			}
			const pallet = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.2, 1.6), new THREE.MeshStandardMaterial({ color: 0xa16207 }));
			pallet.position.set(0, 0.1, 2.3);
			rmGroup.add(pallet);
			for (let r = 0; r < 2; r++) {
				for (let c = 0; c < 4; c++) {
					const ingot = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.25, 0.3), matIngot);
					ingot.position.set(0, 0.35 + r * 0.28, 1.8 + c * 0.34);
					rmGroup.add(ingot);
				}
			}
			scene.add(rmGroup);
			addZoneLabel("1. RAW MATERIALS", -9.5, 2.6, -4.5, ["List", "Foundry Raw Material QC"]);

			// Sand Prep
			const sandGroup = new THREE.Group();
			sandGroup.position.set(-4.0, 0, -5.2);
			for (let i = 0; i < 2; i++) {
				const hopper = new THREE.Mesh(new THREE.BoxGeometry(2.1, 1.4, 1.9), matSteel);
				hopper.position.set(i * 2.4 - 1.2, 0.7, 0);
				hopper.castShadow = true;
				sandGroup.add(hopper);
				const cone = new THREE.Mesh(new THREE.ConeGeometry(0.9, 0.9, 12), matSand);
				cone.position.set(i * 2.4 - 1.2, 1.65, 0);
				sandGroup.add(cone);
				registerZone(hopper, "Sand Mixing & Prep", ["List", "Foundry Sand Batch"], "pending_rm_qc");
			}
			const mixerDrum = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 1.0, 16), matYellow);
			mixerDrum.position.set(0, 0.5, 1.8);
			sandGroup.add(mixerDrum);
			scene.add(sandGroup);
			addZoneLabel("2. SAND PREP", -4.0, 2.9, -5.2, ["List", "Foundry Sand Batch"]);

			// Forklift
			const forklift = new THREE.Group();
			const fkBody = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.9, 1.0), matYellow);
			fkBody.position.set(0, 0.55, 0);
			const fkCab = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.9, 0.85), matDarkSteel);
			fkCab.position.set(-0.2, 1.3, 0);
			const fkBin = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.55, 0.9), matSteel);
			fkBin.position.set(1.05, 0.45, 0);
			forklift.add(fkBody, fkCab, fkBin);
			forklift.position.set(-6.5, 0, 1.2);
			scene.add(forklift);
			registerZone(fkBody, "Work Orders", ["List", "Work Order"], "running_work_orders");

			// Gantry Cranes
			function createGantryCrane(xPos, zPos) {
				const crane = new THREE.Group();
				crane.position.set(xPos, 0, zPos);
				const legL = new THREE.Mesh(new THREE.BoxGeometry(0.3, 5.4, 0.3), matYellow);
				legL.position.set(0, 2.7, -3.0);
				const legR = new THREE.Mesh(new THREE.BoxGeometry(0.3, 5.4, 0.3), matYellow);
				legR.position.set(0, 2.7, 3.0);
				const beam = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.45, 6.4), matYellow);
				beam.position.set(0, 5.4, 0);
				crane.add(legL, legR, beam);
				return crane;
			}
			scene.add(createGantryCrane(-2.5, -1.5));

			const ladleGroup = new THREE.Group();
			const cable = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.2, 8), matDarkSteel);
			cable.position.set(0, 1.1, 0);
			const ladlePot = new THREE.Mesh(new THREE.CylinderGeometry(0.48, 0.38, 0.85, 16), matDarkSteel);
			const ladleGlow = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.44, 0.1, 16), matMolten);
			ladleGlow.position.set(0, 0.4, 0);
			ladleGroup.add(cable, ladlePot, ladleGlow);
			ladleGroup.position.set(-2.5, 2.9, -1.5);
			scene.add(ladleGroup);

			// Furnace & Pouring
			const furnaceGroup = new THREE.Group();
			furnaceGroup.position.set(0.8, 0, -2.5);
			const furnaceShell = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.65, 2.3, 24), matDarkSteel);
			furnaceShell.position.set(0, 1.15, 0);
			const moltenPool = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 0.15, 24), matMolten);
			moltenPool.position.set(0, 2.28, 0);
			const furnaceLid = new THREE.Mesh(new THREE.CylinderGeometry(1.8, 1.8, 0.25, 24), matSteel);
			furnaceLid.position.set(-0.2, 3.1, -0.3);
			furnaceGroup.add(furnaceShell, moltenPool, furnaceLid);
			scene.add(furnaceGroup);
			registerZone(furnaceShell, "3. Melting & Test Bar QC", ["List", "Foundry Heat"], "active_heats");
			addZoneLabel("3-4. MELTING & POURING", 0.5, 4.2, -2.2, ["List", "Foundry Heat"]);

			const pourStream = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.09, 1.7, 10), matMolten);
			pourStream.position.set(-0.9, 1.5, -1.3);
			pourStream.rotation.z = 0.25;
			scene.add(pourStream);

			const mould1 = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.9, 1.5), matMould);
			mould1.position.set(-1.3, 0.45, -0.8);
			const mouldGlow1 = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.1, 0.65), matMolten);
			mouldGlow1.position.set(-1.3, 0.92, -0.8);
			const mould2 = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.9, 1.5), matMould);
			mould2.position.set(0.6, 0.45, 0.6);
			scene.add(mould1, mouldGlow1, mould2);
			registerZone(mould1, "Pouring Entry", ["List", "Foundry Pouring Entry"], "pouring_entries");
			registerZone(mould2, "Moulding & QC", ["List", "Foundry Moulding"], "casting_lots");

			const robotGroup = new THREE.Group();
			robotGroup.position.set(-3.3, 0, 0.8);
			const rBase = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.65, 0.5, 16), matDarkSteel);
			rBase.position.set(0, 0.25, 0);
			const rArm1 = new THREE.Mesh(new THREE.BoxGeometry(0.4, 1.6, 0.4), matYellow);
			rArm1.position.set(0.2, 1.2, 0);
			rArm1.rotation.z = -0.3;
			const rArm2 = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.3, 0.3), matYellow);
			rArm2.position.set(0.95, 1.85, 0);
			robotGroup.add(rBase, rArm1, rArm2);
			scene.add(robotGroup);

			// Conveyor, Finishing & QC
			const conveyor = new THREE.Mesh(new THREE.BoxGeometry(9.5, 0.55, 1.4), matDarkSteel);
			conveyor.position.set(4.5, 0.3, 2.2);
			conveyor.rotation.y = -0.35;
			scene.add(conveyor);
			registerZone(conveyor, "5. Shakeout & Casting Lots", ["List", "Foundry Shakeout Lot"], "casting_lots");

			const movingCastings = [];
			for (let i = 0; i < 3; i++) {
				const part = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.35, 0.65), matMould);
				part.position.set(1.5 + i * 2.5, 0.72, 1.1 + i * 0.9);
				scene.add(part);
				movingCastings.push({ mesh: part, offset: i * 0.33 });
			}

			const boothGroup = new THREE.Group();
			boothGroup.position.set(5.4, 0, 0.8);
			const boothBody = new THREE.Mesh(new THREE.BoxGeometry(2.2, 2.6, 2.0), matSteel);
			boothBody.position.set(0, 1.3, 0);
			const boothSpark = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.7, 0.15), matMolten);
			boothSpark.position.set(0, 1.1, 1.02);
			boothGroup.add(boothBody, boothSpark);
			scene.add(boothGroup);
			registerZone(boothBody, "6. Finishing & Labour", ["List", "Foundry Operation Entry"], "casting_lots");
			addZoneLabel("5-7. SHAKEOUT, FINISHING & QC", 5.8, 3.2, 0.8, ["List", "Foundry Operation Entry"]);

			scene.add(createGantryCrane(4.2, 0.5));

			const qcStation = new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.5, 1.5), matSteel);
			qcStation.position.set(8.2, 0.75, 2.8);
			scene.add(qcStation);
			registerZone(qcStation, "7. Final QC & Load Test", ["List", "Foundry Final QC"], "final_qc_ready");

			// Finished Goods Racks
			const rackGroup = new THREE.Group();
			rackGroup.position.set(10.5, 0, -1.2);
			for (let s = 0; s < 3; s++) {
				const shelf = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 4.2), matSteel);
				shelf.position.set(0, 0.5 + s * 1.1, 0);
				rackGroup.add(shelf);
				for (let p = -1; p <= 1; p++) {
					const fgPart = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.4, 0.9), matIngot);
					fgPart.position.set(0, 0.76 + s * 1.1, p * 1.2);
					rackGroup.add(fgPart);
				}
			}
			const rackHit = new THREE.Mesh(new THREE.BoxGeometry(1.8, 3.2, 4.4), new THREE.MeshBasicMaterial({ visible: false }));
			rackHit.position.set(0, 1.6, 0);
			rackGroup.add(rackHit);
			scene.add(rackGroup);
			registerZone(rackHit, "8. Packing & Finished Goods", ["List", "Foundry Packing Entry"], "packed_entries");
			addZoneLabel("8. PACKING & DISPATCH", 10.5, 3.7, -1.2, ["List", "Foundry Packing Entry"]);

			// Pointer Controls
			let isDragging = false;
			let dragDist = 0;
			let prevX = 0;
			let prevY = 0;
			const raycaster = new THREE.Raycaster();
			const mouse = new THREE.Vector2();
			const $tooltip = $("#foundry-tooltip");

			renderer.domElement.addEventListener("pointerdown", (e) => {
				isDragging = true;
				dragDist = 0;
				prevX = e.clientX;
				prevY = e.clientY;
			});
			window.addEventListener("pointerup", () => (isDragging = false));
			renderer.domElement.addEventListener("pointermove", (e) => {
				const rect = renderer.domElement.getBoundingClientRect();
				if (isDragging) {
					const dx = e.clientX - prevX;
					const dy = e.clientY - prevY;
					dragDist += Math.abs(dx) + Math.abs(dy);
					camAngle += dx * 0.008;
					camPitch = Math.max(0.25, Math.min(1.25, camPitch + dy * 0.006));
					prevX = e.clientX;
					prevY = e.clientY;
					return;
				}
				mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
				mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
				raycaster.setFromCamera(mouse, camera);
				const hits = raycaster.intersectObjects(clickables);
				if (hits.length > 0) {
					const ud = hits[0].object.userData;
					renderer.domElement.style.cursor = "pointer";
					$tooltip.html(`<b>${ud.title}</b><br>Count: <b>${latestData[ud.statKey] ?? 0}</b>`).css({
						display: "block",
						left: `${e.clientX - rect.left + 12}px`,
						top: `${e.clientY - rect.top + 12}px`,
					});
				} else {
					renderer.domElement.style.cursor = "grab";
					$tooltip.hide();
				}
			});
			renderer.domElement.addEventListener("wheel", (e) => {
				e.preventDefault();
				camZoom = Math.max(0.65, Math.min(2.0, camZoom - e.deltaY * 0.001));
			});
			renderer.domElement.addEventListener("click", (e) => {
				if (dragDist > 6) return;
				const rect = renderer.domElement.getBoundingClientRect();
				mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
				mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
				raycaster.setFromCamera(mouse, camera);
				const hits = raycaster.intersectObjects(clickables);
				if (hits.length > 0 && hits[0].object.userData.route) {
					frappe.set_route(...hits[0].object.userData.route);
				}
			});

			const clock = new THREE.Clock();
			function animate() {
				requestAnimationFrame(animate);
				const t = clock.getElapsedTime();

				lookTarget.lerp(desiredLook, 0.08);
				updateCamera();

				if (activeFocusStep) {
					const c = zoneCoords[activeFocusStep.zone] || { x: 0, z: 0 };
					focusRing.visible = true;
					focusRing.position.set(c.x, 0.06, c.z);
					const s = 1 + Math.sin(t * 5) * 0.12;
					focusRing.scale.set(s, s, 1);
				} else {
					focusRing.visible = false;
				}

				const stepKey = activeFocusStep ? activeFocusStep.key : null;
				const meltingActive = (latestData.active_heats || 0) > 0 || stepKey === "melting";
				const pouringActive = (latestData.pouring_entries || 0) > 0 || meltingActive || stepKey === "pouring";
				const finishingActive = (latestData.casting_lots || 0) > 0 || (latestData.final_qc_ready || 0) > 0 || ["shakeout", "finishing", "final_qc"].includes(stepKey);
				const rmActive = (latestData.running_work_orders || 0) > 0 || (latestData.pending_rm_qc || 0) > 0 || ["order", "rm_sand"].includes(stepKey);

				furnaceLight.intensity = meltingActive ? 1.6 + Math.sin(t * 4) * 0.4 : 0.4;
				matMolten.emissiveIntensity = meltingActive ? 1.4 + Math.sin(t * 5) * 0.3 : 0.4;
				pourStream.visible = pouringActive;
				mouldGlow1.visible = pouringActive;

				if (rmActive || meltingActive) {
					mixerDrum.rotation.y += 0.04;
					forklift.position.x = -6.5 + Math.sin(t * 0.9) * 1.4;
				}
				if (pouringActive) {
					ladleGroup.position.z = -1.5 + Math.sin(t * 0.8) * 1.2;
					robotGroup.rotation.y = Math.sin(t * 1.3) * 0.35;
				}
				boothSpark.visible = finishingActive && Math.sin(t * 12) > 0;
				if (finishingActive) {
					movingCastings.forEach((c) => {
						const p = (t * 0.15 + c.offset) % 1;
						c.mesh.position.set(1.2 + p * 7.2, 0.72, 1.0 + p * 2.6);
					});
				}

				labels3D.forEach((item) => {
					const v = item.pos.clone().project(camera);
					item.el.style.left = `${(v.x * 0.5 + 0.5) * width}px`;
					item.el.style.top = `${(-v.y * 0.5 + 0.5) * height}px`;
				});

				renderer.render(scene, camera);
			}
			animate();
		} catch (err) {
			render2DFallback(container);
		}
	}

	function loadData() {
		frappe.call({
			method: "casting_foundry.casting_foundry.page.foundry_control_tower.foundry_control_tower.get_control_tower_data",
			args: { sales_order: selectedOrder || null },
			callback: (r) => {
				if (r.message) {
					renderOrderDropdown(r.message.sales_orders);
					renderKPIs(r.message);
					renderStepper(r.message.steps);
				}
			},
		});
		frappe.call({
			method: "casting_foundry.api.foundry_hooks.get_my_pending_foundry_tasks",
			callback: (r) => {
				if (r.message) renderPendingTasks(r.message);
			},
		});
	}

	$("#foundry-order-select").on("change", function () {
		selectedOrder = $(this).val();
		loadData();
	});

	$("#foundry-tour-btn").on("click", function () {
		if (tourTimer) {
			clearInterval(tourTimer);
			tourTimer = null;
			$(this).text("▶ Play Step-by-Step Making View");
			return;
		}
		const steps = latestData.steps || [];
		if (!steps.length) return;
		let idx = 0;
		$(this).text("⏹ Stop Step Tour");
		focusStep(steps[idx]);
		tourTimer = setInterval(() => {
			idx = (idx + 1) % steps.length;
			focusStep(steps[idx]);
		}, 3000);
	});

	loadData();
	init3DScene();
	frappe.realtime.on("casting_foundry_update", loadData);
	page.set_primary_action("Refresh", loadData, "refresh");
};
