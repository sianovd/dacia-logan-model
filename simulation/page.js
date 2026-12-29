'use strict';
(async () => {
  const $ = s => document.querySelector(s), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), { G } = CarSim, n = fmt, PI = Math.PI;
  const prog = $('#prog');
  let THREE, OrbitControls;
  try {
    THREE = await import('three');
    ({ OrbitControls } = await import('three/addons/controls/OrbitControls.js'));
  } catch (e) { $('#load').textContent = 'Nepodařilo se stáhnout knihovnu pro 3D. Zkontroluj připojení a načti stránku znovu.'; return; }
  prog.value = 30;
  await new Promise(r => setTimeout(r, 20));

  // ------------------------------------------------------------------ the car from Blender
  const M = window.MODEL, bin = atob(M.data), buf = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
  M.data = null;
  const pos = new Uint16Array(buf.buffer, 0, M.nv * 3), idx = new Uint16Array(buf.buffer, M.nv * 6, M.ni), nor = new Int8Array(buf.buffer, M.nv * 6 + M.ni * 2, M.nv * 3);
  prog.value = 60;
  await new Promise(r => setTimeout(r, 20));

  const stage = $('#stage'), renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.domElement.className = 'gl';
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
  stage.prepend(renderer.domElement);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, 1, 0.02, 60);
  cam.up.set(0, 0, 1);
  const orbit = new OrbitControls(cam, renderer.domElement);
  orbit.enableDamping = true; orbit.minDistance = 0.12; orbit.maxDistance = 14; orbit.zoomToCursor = true;
  scene.add(new THREE.HemisphereLight(0xe8eefc, 0x4a4440, 2.1));
  for (const [x, y, z, i] of [[4, 5, 7, 2.6], [-6, -4, 4, 1.1], [2, -6, 2, .8]]) { const l = new THREE.DirectionalLight(0xffffff, i); l.position.set(x, y, z); scene.add(l); }

  const CASE = /^(Cylinder_block|Cylinder_head|Head_gasket|Rocker_cover|Seal_rocker_cover|Cover_|Oil_sump|Oil_filler|Cap_oil|Cylinder_bore|Spark_plug_well|Gearbox_JH3|Gearbox_cover|Gearbox_label|Gearbox_bracket|Gearbox_levers|Housing_clutch|Intake_(plenum|runner|snorkel|tongue|flange|seal)|Accessory_bracket|Body_oil_pump|Mount_|Bracket_mount|Air_filter|Throttle_body|Exhaust_manifold|Heat_shield_man|Port_|Combustion|Hose_(upper|lower|heater)|Fuel_(rail$|line|tank)|LPG_(line|hose|small|tank|reducer)|Separator|Breather|Radiator$|Brake_booster$|Aircon_compressor$|Alternator$|Starter$|Water_pump$|Fuel_pump$)/;
  const GHOST = /^(Body|Glass|Interior|Lighting)$/;
  const NAVY = new THREE.Color('#1c2850');
  const WHEEL = /^(Tyre|Wheel_rim|Hubcap|Wheel_bolts|Inflation_valve|Brake_disc|Screws_disc|Brake_drum|Hub_front|Flange_hub|Reluctor_ring_ABS)_(FL|FR|RL|RR|L|R)$|^Nut_driveshaft_(left|right)$/;
  // moving parts get their own mesh: name pattern -> key of the mover
  const SD = { left: 'FL', right: 'FR' };
  const MOVE = [[/^(Piston|Ring_set_piston|Piston_pin)_(\d)$/, m => 'pis' + m[2]], [/^Connecting_rod_(\d)$/, m => 'rod' + m[1]],
    [/^(Crankshaft|Flywheel(?:_ring_gear)?|Pressure_plate|Pulley_crankshaft|Timing_gear_crank)$/, () => 'crank'], [/^(Camshaft|Pulley_cam)$/, () => 'cam'],
    [/^Valves_(intake|exhaust)_(\d)$/, m => 'val' + m[1] + m[2]], [/^Springs_valve_(intake|exhaust)_(\d)$/, m => 'spr' + m[1] + m[2]],
    [/^(?:Rocker|Adjusting_bolts)_(intake|exhaust)_(\d)$/, m => 'rok' + m[1] + m[2]], [/^Throttle_plate$/, () => 'plate'],
    [/^(Friction_disc_clutch|Gearbox_input_shaft|Gearbox_reverse_pinion)$/, () => 'input'], [/^Gearbox_output_shaft$/, () => 'output'], [/^Gearbox_gear_(\d)$/, m => 'gear' + m[1]],
    [/^Gearbox_sleeve_(.+)$/, m => 'slv' + m[1]], [/^Differential$/, () => 'diff'], [/^Fan$/, () => 'fan'], [/^Alternator_(pulley|rotor)$/, () => 'alt'],
    [/^Pulley_power/, () => 'ps'], [/^(Pulley_water_pump|Water_pump_impeller)$/, () => 'wp'],
    [/^Oil_pump_rotor_(inner|outer)$/, m => 'oil' + m[1]], [/^Tensioner_pulley_timing$/, () => 'tt'], [/^Tensioner_wheel_accessory$/, () => 'ta'], [/^Aircon_compressor_pulley$/, () => 'acp'], [/^Aircon_(clutch_plate|swash_plate)$/, () => 'acs'],
    [/^Starter_(armature|pinion)$/, m => 'st' + m[1]], [/^Fuel_pump_rotor$/, () => 'fpr'], [/^Blower_wheel$/, () => 'blw'], [/^Brake_booster_diaphragm$/, () => 'dia'],
    [/^Gearbox_reverse_(gear|idler)$/, m => 'rev' + m[1]], [/^Gearbox_synchro_(\d)$/, m => 'syn' + m[1]], [/^Differential_side_gear_(left|right)$/, m => 'sg' + m[1]], [/^Differential_pinion_(left|right)$/, m => 'dp' + m[1]],
    [/^Release_fork_clutch$/, () => 'fork'], [/^Clutch_release_bearing$/, () => 'relb'], [/^Gear_lever$/, () => 'glv'], [/^Lever_handbrake$/, () => 'hbl'],
    [/^(Steering_wheel|Airbag_driver)$/, () => 'stw'], [/^(Intermediate_shaft_steering|Universal_joint_steering_\w+)$/, () => 'sts'], [/^Pinion_steering$/, () => 'stp'], [/^Wiper_(?:arm|blade)_(driver|passenger|rear)$/, m => 'wi' + m[1]],
    // front corner: what goes up and down with the wheel and turns with the steering
    [/^(?:Steering_knuckle|Bearing_front|Circlip_bearing|Bracket_caliper|Bolts_bracket_caliper|Guide_pins_caliper|Cover_disc|Sensor_ABS|Bolt_sensor_ABS|Damper_front|Fork_damper|Bolt_fork_damper|Cup_spring_front|Bracket_hose_on_strut|Clamp_hose_strut|Ball_joint|Ball_joint_end|Nut_pin_end|Bolt_ball_joint)_(FL|FR)(?:_\d)?$/, m => 'up' + m[1]],
    [/^(?:Caliper|Brake_pad_outer|Bleed_bolt_caliper)_(FL|FR)$/, m => 'cal' + m[1]], [/^(?:Brake_pad_inner|Caliper_piston)_(FL|FR)$/, m => 'pad' + m[1]],
    [/^Lower_arm_(FL|FR)$/, m => 'arm' + m[1]], [/^Spring_front_(FL|FR)$/, m => 'cs' + m[1]], [/^Link_rod_anti_roll_bar_(FL|FR)$/, m => 'lnk' + m[1]], [/^(?:Tie_rod|Rod_end|Lock_nut_rod)_(FL|FR)$/, m => 'tie' + m[1]], [/^Boot_seal_rack_(L|R)$/, m => 'rbtF' + m[1]],
    [/^(?:Driveshaft|Boot_seal_outer|Boot_seal_inner)_(left|right)$/, m => 'dsh' + SD[m[1]]], [/^Joint_inner_(left|right)$/, m => 'jin' + SD[m[1]]], [/^Joint_outer_(left|right)$/, m => 'jou' + SD[m[1]]],
    [/^Brake_hose_(\w\w)$/, m => 'bh' + m[1]], [/^Cable_sensor_ABS_(\w\w)$/, m => 'cb' + m[1]],
    // rear corner: everything on the trailing arm
    [/^(?:Arm_rear|Flange_arm|Bracket_damper|Bolt_damper_lower|Cup_spring_rear|Bracket_hose_rear)_(L|R)$/, m => 'raR' + m[1]],
    [/^(?:Pin_hub|Nut_hub|Cap_hub|Bolts_pin|Shield_brake|Support_brake_shoe|Brake_wheel_cylinder|Bolts_wheel_cylinder|Bleed_bolt_wheel_cylinder|Lever_handbrake|Hold_down_spring_\w+|Spacer_adjuster|Spring_brake_shoe_\w+|End_cable|Brake_piping_arm|Sensor_ABS|Bolt_sensor_ABS)_(RL|RR)$/, m => 'ra' + m[1]],
    [/^Brake_shoe_(front|rear)_(RL|RR)$/, m => 's' + m[1][0] + m[2]], [/^Damper_rear_(L|R)$/, m => 'dtR' + m[1]], [/^Damper_rod_rear_(L|R)$/, m => 'drR' + m[1]], [/^Spring_rear_(L|R)$/, m => 'rsR' + m[1]], [/^Cable_handbrake_(L|R)$/, m => 'hcR' + m[1]], [/^Pedal_(accelerator|brake|clutch)$/, m => 'ped' + m[1]]];
  const moverKey = nm => { for (const [r, f] of MOVE) { const m = nm.match(r); if (m) return f(m); } const w = nm.match(WHEEL); if (w) { const s = w[2] || w[3]; return 'wh' + ({ L: 'RL', R: 'RR', left: 'FL', right: 'FR' }[s] || s); } return null; };

  const groups = new Map(), parts = [];
  M.parts.forEach((r, k) => {
    const [name, sys, v0, vn, i0, inn, lo, size, mt, og] = r, mv = moverKey(name), kind = CASE.test(name) ? 'case' : GHOST.test(sys) && !/^Pedal|^Ignition_sw|^Gear_lever|^LPG_sw|^Instrument/.test(name) ? 'body' : 'rest';
    const metal = M.mats[mt][4] > .5 ? 1 : 0, glass = sys === 'Glass' && name.startsWith('Glass') ? 1 : 0;
    const p = { name, sys, v0, vn, i0, inn, lo, size, mt, og, kind, mv, c: [lo[0] + size[0] / 2, lo[1] + size[1] / 2, lo[2] + size[2] / 2] };
    parts.push(p);
    const key = [mv || '', kind, metal, glass].join('|');
    if (!groups.has(key)) groups.set(key, { mv, kind, metal, glass, list: [], v: 0, i: 0 });
    const g = groups.get(key); g.list.push(p); g.v += vn; g.i += inn;
  });
  const REAL = new Set(M.real), byName = {}; for (const p of parts) byName[p.name] = p;
  const ORG = { f: '#4fc3f7', b: '#4fc3f7', p: '#4fc3f7', k: '#f2a33c', v: '#f2a33c', m: '#8c8c92', o: '#8c8c92', u: '#d95f9a' }; let byOrigin = false;
  const op = { body: .1, case: .14, rest: 1 }, matsBy = { body: [], case: [], rest: [] }, movers = {}, pick = [];
  const root = new THREE.Group(); scene.add(root);
  const col = new THREE.Color();
  function fill(g, P, N, C, I) {
    let v = 0, i = 0;
    for (const p of g) {
      const m = M.mats[p.mt];
      col.setRGB(m[0], m[1], m[2]);
      if (p.kind === 'body' && p.sys === 'Body' && m[2] > m[0] * 1.15) col.copy(NAVY);
      // the model colours systems like a diagram; here the parts get closer to their real greys
      if (REAL.has(p.mt)) ; else if (/^(Engine|Fuel_Intake|Clutch_Gearbox|Front_axle|Rear_axle|Brakes|Steering|Engine_control|Cooling)$/.test(p.sys) && p.name !== 'Throttle_plate' && !/^(Port|Combustion|Gearbox_sl|Dipstick|Cap_oil)/.test(p.name)) { const y = .3 * col.r + .55 * col.g + .15 * col.b; col.lerp(new THREE.Color(y, y, y * 1.04), .86); }
      if (/^(Glass)/.test(p.name)) col.set('#5d7480');
      if (byOrigin) col.set(ORG[p.og]);
      for (let k = 0; k < p.vn; k++) for (let a = 0; a < 3; a++) {
        P[(v + k) * 3 + a] = p.lo[a] + pos[(p.v0 + k) * 3 + a] / 65535 * p.size[a];
        N[(v + k) * 3 + a] = nor[(p.v0 + k) * 3 + a];
        if (C) C[(v + k) * 3 + a] = [col.r, col.g, col.b][a] * 255;
      }
      for (let k = 0; k < p.inn; k++) I[i + k] = idx[p.i0 + k] + v;
      p.f0 = i / 3; p.gv ??= v; v += p.vn; i += p.inn;
    }
  }
  function geometry(list, colors) {
    const v = list.reduce((a, p) => a + p.vn, 0), i = list.reduce((a, p) => a + p.inn, 0), geo = new THREE.BufferGeometry();
    const P = new Float32Array(v * 3), N = new Int8Array(v * 3), C = colors ? new Uint8Array(v * 3) : null, I = new Uint32Array(i);
    fill(list, P, N, C, I);
    geo.setAttribute('position', new THREE.BufferAttribute(P, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(N, 3, true));
    if (C) geo.setAttribute('color', new THREE.BufferAttribute(C, 3, true));
    geo.setIndex(new THREE.BufferAttribute(I, 1));
    return geo;
  }
  const mover = k => movers[k] ||= (() => { const o = new THREE.Group(); o.matrixAutoUpdate = false; root.add(o); return o; })();
  for (const g of groups.values()) {
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, metalness: g.metal ? .55 : .02, roughness: g.kind === 'body' ? .6 : g.metal ? .42 : .7 });
    const mesh = new THREE.Mesh(geometry(g.list, true), mat);
    mesh.userData = { list: g.list, kind: g.kind }; for (const p of g.list) p.mesh = mesh; mat.userData.k = g.glass ? .45 : 1;
    matsBy[g.kind].push([mat, mesh]);
    pick.push(mesh); (g.mv ? mover(g.mv) : root).add(mesh);
  }
  function recolor(v) {
    byOrigin = v;
    for (const m of pick) { const a = m.geometry.attributes, n3 = a.position.count * 3; fill(m.userData.list, new Float32Array(n3), new Int8Array(n3), a.color.array, new Uint32Array(m.geometry.index.count)); a.color.needsUpdate = true; }
  }
  function opacity(kind, o) {
    op[kind] = o; if (kind === 'body') pm.depthTest = o > .9;     // a closed body hides the flows
    for (const [m, mesh] of matsBy[kind]) {
      const a = o * m.userData.k, t = a < .97;
      if (m.transparent !== t) { m.transparent = t; m.needsUpdate = true; }
      m.opacity = a; m.depthWrite = !t || a > .6; mesh.visible = a > .015; mesh.renderOrder = t ? (kind === 'body' ? 6 : 4) : 0;
    }
  }
  prog.value = 85;

  // road under the car: its picture moves by the calculated position and heading; the slope tilts everything
  const world = new THREE.Group(); scene.add(world); world.add(root); root.matrixAutoUpdate = false;
  const tile = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#3a3a3b'; x.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 5200; i++) { const g = 40 + Math.random() * 40 | 0; x.fillStyle = `rgba(${g},${g},${g},.55)`; x.fillRect(Math.random() * 512, Math.random() * 512, 2, 2); }
    x.fillStyle = '#9b9b97'; x.fillRect(60, 0, 250, 8); x.fillRect(60, 504, 250, 8); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.matrixAutoUpdate = false; return t;
  })();
  const floorG = new THREE.CircleGeometry(9, 64), fuv = floorG.attributes.uv, fps = floorG.attributes.position; for (let i = 0; i < fuv.count; i++) fuv.setXY(i, fps.getX(i), fps.getY(i));
  const floor = new THREE.Mesh(floorG, new THREE.MeshStandardMaterial({ map: tile, roughness: .95, transparent: true, opacity: .92 })); floor.position.set(-1.106, 0, -.004); world.add(floor);
  const bump = new THREE.Mesh((() => { const q = []; for (let i = 0; i <= 16; i++) q.push(new THREE.Vector2(i / 16 * CarSys.C.bumpL, CarSys.C.bump * Math.sin(PI * i / 16) ** 2)); return new THREE.ExtrudeGeometry(new THREE.Shape(q), { depth: 2.2, bevelEnabled: false }).rotateX(PI / 2).translate(0, 1.1, 0); })(), new THREE.MeshStandardMaterial({ color: 0xc9a227, roughness: .9 })); bump.visible = false; world.add(bump);

  // ------------------------------------------------------------------ things that are not in the model: gas, flame, spark, spray
  const CX = .22, CZ = .36, DECK = .55, CY = [.05575, -.01975, -.09525, -.17075], PIN = DECK - .029, ccol = ['--c1', '--c2', '--c3', '--c4'].map(v => getComputedStyle(document.documentElement).getPropertyValue(v).trim());
  const cylGeo = new THREE.CylinderGeometry(.0338, .0338, 1, 40).rotateX(PI / 2).translate(0, 0, -.5);
  const roof = new THREE.SphereGeometry(.0335, 32, 10, 0, 2 * PI, 0, PI / 2).rotateX(PI / 2).scale(1, 1, .32);
  const gas = CY.map((y, i) => {
    const mt = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false }), g = new THREE.Mesh(cylGeo, mt), r = new THREE.Mesh(roof, mt);
    g.position.set(CX, y, DECK); r.position.set(CX, y, DECK); g.renderOrder = r.renderOrder = 2; root.add(g, r);
    const fl = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffb347, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending })); fl.position.set(CX, y, DECK + .006); fl.renderOrder = 3; root.add(fl);
    const sp = new THREE.Mesh(new THREE.IcosahedronGeometry(.0035, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); sp.position.set(CX, y, DECK + .008); root.add(sp);
    const cone = (hex) => { const c = new THREE.Mesh(new THREE.ConeGeometry(.010, .05, 18, 1, true).translate(0, -.025, 0), new THREE.MeshBasicMaterial({ color: hex, transparent: true, opacity: .6, depthWrite: false, side: THREE.DoubleSide, toneMapped: false })); c.renderOrder = 5; root.add(c); return c; };
    const aim = (o, a, b) => { o.position.set(...a); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize()); };
    const inj = cone(0xffd84a), lpg = cone(0xff9d5c); aim(inj, [.345, y, .598], [.29, y, .583]); const L = M.paths['LPG_small_hose_' + (i + 1)].at(-1); aim(lpg, L, [L[0] + .02, L[1], L[2] - .03]);
    return { y, g, r, fl, sp, inj, lpg };
  });

  // ------------------------------------------------------------------ flows inside the real pipes
  const LAYERS = { air: ['Vzduch', '#8fd0ff'], fuel: ['Palivo', '#ffd84a'], elec: ['Elektřina', '#c9a6ff'], exh: ['Spaliny', '#ff8d66'], cool: ['Chlazení', '#4fd6c4'], drive: ['Síla ke kolům', '#ff4b6e'], oil: ['Olej', '#d9a441'], brake: ['Brzdová kapalina', '#ff7ad9'], ac: ['Klimatizace a topení', '#8f9dff'], vap: ['Páry z motoru a nádrže', '#b9cf62'] };
  const on = { air: 1, fuel: 1, elec: 1, exh: 1, cool: 0, drive: 1, oil: 0, brake: 1, ac: 0, vap: 0 };
  const P = M.paths, J = (...a) => a.flatMap(q => typeof q === 'string' ? P[q] : q[0].length ? q : [q]), rev = k => [...P[k]].reverse();
  const flows = [];
  const flow = (layer, pts, v, opt = {}) => {                        // v(car) = real speed in m/s along the points
    const V = pts.map(p => new THREE.Vector3(...p)), s = [0]; for (let i = 1; i < V.length; i++) s.push(s[i - 1] + V[i].distanceTo(V[i - 1]));
    const L = s.at(-1), N = Math.max(3, Math.min(150, Math.round(L / (opt.gap || .035))));
    flows.push({ layer, V, s, L, N, v, ph: 0, r: opt.r || .006, sig: opt.sig, size: opt.size || 1, hue: opt.hue && new THREE.Color(), hueF: opt.hue, show: opt.show, fill: opt.fill, jit: Array.from({ length: N }, () => [Math.random() - .5, Math.random() - .5, Math.random() - .5]) });
  };
  const rho = 1.2, A = { sn: 1.6e-3, tb: 1.1e-3, run: 6.6e-4 };
  flow('air', J([.70, -.11, .716], 'Intake_snorkel', [.27, .02, .73], [.2, -.05, .735], [.13, .02, .74], [.05, .13, .752], 'Air_filter_outlet', [.042, .045, .735], [.042, .0, .735], [.036, -.03, .728]), c => c.fThr / rho / A.sn, { r: .014 });
  CY.forEach((y, i) => {
    const q = c => c.cyl[i], a = P['Intake_runner_' + (i + 1)];
    flow('air', J([.036, -.02, .72], [.036, a[0][1], .72], a), c => q(c).q / (c.pm / 287 / 300) / A.run, { r: .008 });
    for (const e of [-1, 1]) {
      flow('air', [[.322, y, .5875], [.285, y + e * .007, .59], [.258, y + e * .014, .587], [.239, y + e * .015, .564], [.232, y + e * .012, .545]], c => q(c).li > 1e-4 ? q(c).fi / 1.1 / A.run : 0, { r: .006, gap: .012 });
      flow('exh', [[.207, y + e * .013, .546], [.2, y + e * .015, .564], [.18, y + e * .013, .585], [.15, y + e * .006, .585], [.12, y, .575]], c => q(c).le > 1e-4 ? q(c).fe / .4 / 5e-4 : 0, { r: .005, gap: .012 });
    }
    const f = P.Front_pipe[0];
    flow('exh', [[.12, y, .575], [.116, y, .552], [.08, y + .004, .546], [.046, y * .72 + .026, .508], [f[0] + .02, f[1] - .012, f[2] + .02], f], c => q(c).le > 1e-4 ? q(c).fe / .4 / 7e-4 : 0, { r: .008 });
    // ignition: a pulse runs through the lead with each spark (the coil fires pairs 1+4 and 2+3)
    flow('elec', J('HT_lead_' + (i + 1), [.22, y, .565]), null, { sig: 'spark' + i, r: .001, gap: .02, size: 1.3 });
    flow('elec', P['EC_Branch_injector_' + (i + 1)], null, { sig: 'inj' + i, r: .001, gap: .015 });
    flow('fuel', [[.355, y, .646], [.35, y, .62], [.345, y, .6]], c => c.fuel === 'lpg' ? 0 : c.running && !c.cut ? .3 + c.fuelRate * 300 : 0, { r: .003, gap: .012 });
    flow('fuel', P['LPG_small_hose_' + (i + 1)], c => c.fuel === 'lpg' && !c.cut ? c.fuelRate * 4e4 : 0, { r: .003, gap: .02 });
  });
  const vf = c => c.fuel === 'petrol' && c.running && !c.cut ? .12 + c.fuelRate * 250 : 0, vg = c => c.fuel === 'lpg' && !c.cut ? c.fuelRate * 2e4 : 0;
  flow('fuel', J([-2.05, .15, .26], [-2.05, .13, .38], 'Fuel_line', 'Fuel_rail'), vf, { r: .003, gap: .045 });
  flow('fuel', P.LPG_line, c => c.fuel === 'lpg' && !c.cut ? .1 + c.fuelRate * 300 : 0, { r: .003, gap: .045 });
  flow('fuel', J([-.3, -.45, .66], [-.2, -.45, .64], 'LPG_hose_reducer_filter', 'LPG_hose_filter_rail', [-.022, -.05, .835]), vg, { r: .005 });
  const vx = c => Math.max(c.fExh, 0) / .45 / 1.4e-3;
  flow('exh', J('Front_pipe', 'Middle_pipe', 'Exhaust_rear_pipe', [-3.1, -.505, .28], [-3.3, -.49, .27], [-3.38, -.46, .22], [-3.47, -.45, .195]), vx, { r: .014 });
  flow('exh', [[-3.47, -.45, .195], [-3.75, -.45, .19], [-4.1, -.46, .24], [-4.4, -.48, .34]], vx, { r: .05, gap: .03 });
  const wp = c => c.rpm / 3000, vr = c => wp(c) * c.stat;
  flow('cool', J('Hose_upper', [.68, .27, .6], [.68, .1, .55], [.68, -.1, .42], [.68, -.27, .3], 'Hose_lower', 'Inlet_pipe_pump'.length && rev('Inlet_pipe_pump')), vr, { r: .01 });
  for (const x of [.268, .172]) flow('cool', [[.15, -.215, .465], [x, -.2, .45], [x, -.1, .47], [x, .0, .49], [x, .09, .51], [.24, .11, .548]], wp, { r: .012 });
  flow('cool', J('Hose_heater_supply', 'Hose_heater_supply_heater_core'), wp, { r: .005 });
  flow('cool', J(rev('Hose_heater_outlet_heater_core'), rev('Hose_heater_outlet')), wp, { r: .005 });
  // electricity: speed stands for the current, a real electron is far slower
  const amp = a => Math.sign(a) * Math.min(3, Math.abs(a) / 40);
  flow('elec', P.Cable_starter, c => amp(c.I.start || 0), { r: .004 });
  flow('elec', J('Cable_alternator', rev('Cable_starter')), c => amp(c.I.alt || 0), { r: .004 });
  flow('elec', P.Cable_plus_fusebox, c => amp(c.key ? c.I.load : 0), { r: .003 });
  flow('elec', J('Harness_to_cabin'), c => amp(c.key ? 14 : 0), { r: .004 });
  flow('elec', J(rev('Harness_pedal_accelerator'), rev('Harness_to_cabin')), null, { sig: 'pedal', r: .001, gap: .03, size: 1.2 });
  flow('elec', J([.02, .517, .655], [.1, .3, .57], [-.05, .12, .52], 'Harness_to_throttle_body'), null, { sig: 'pedal', r: .001, gap: .03, size: 1.2 });
  flow('elec', J('Harness_to_coil'), c => c.running ? .4 : 0, { r: .001 });
  flow('elec', P.Harness_fuel_pump, c => c.pump ? .25 : 0, { r: .002, gap: .06 });
  flow('elec', rev('Harness_to_lambda_upper'), c => c.closed ? .3 : 0, { r: .001 });
  // torque path
  const OUT = [.040 + .18 * (.20591 - .107) / .20591, .26 + .1 * (.20591 - .107) / .20591], vt = c => c.TC ? Math.sign(c.TC) * (.15 + Math.abs(c.TC) / 60) : 0;
  const gy = [0, .318, .346, .374, .402, .44];
  flow('drive', [[CX, -.21, CZ], [CX, .14, CZ]], c => c.tq > 0 ? .1 + c.tq / 60 : c.tq / 60, { r: .012, size: 1.5 });
  for (let g = 1; g < 6; g++) flow('drive', [[CX, .14, CZ], [CX, gy[g], CZ], [OUT[0], gy[g], OUT[1]], [OUT[0], .225, OUT[1]], [.04, .225, .26]], c => c.gear === g ? vt(c) : 0, { r: .008, size: 1.5 });
  flow('drive', [[CX, .14, CZ], [CX, .302, CZ], [.2596, .302, .295], [OUT[0], .302, OUT[1]], [OUT[0], .225, OUT[1]], [.04, .225, .26]], c => c.gear < 0 ? Math.abs(vt(c)) : 0, { r: .008, size: 1.5 });
  for (const e of [1, -1]) flow('drive', [[.04, .225, .26], [.045, e > 0 ? .38 : .13, .256], [.0095, e * .7, .3015], [0, e * .78, .311], [0, e * .8, .16], [0, e * .8, .0]], vt, { r: .008, size: 1.5 });
  // oil: strainer, pump, filter, main bearings, camshaft and rockers
  const vo = c => c.oilQ * 6e3, ofl = (a, b) => ({ r: .002, gap: .012, fill: c => (c.oilFill - a) / (b - a), show: c => c.oilP > .1 ? .6 : 0 });
  flow('oil', [[.22, -.06, .248], [.22, -.12, .255], [.225, -.195, .275], [.232, -.21, .325], [.245, -.21, .36], [.22, -.21, .39], [.19, -.21, .375], [.15, -.205, .385], [.1, -.17, .388]], vo, ofl(0, .4));
  flow('oil', [[.1, -.142, .398], [.135, -.142, .4], [.135, .094, .4]], vo, ofl(.4, .7)); flow('oil', [[.135, -.142, .4], [.135, -.203, .4], [.135, -.203, .655]], vo, ofl(.5, .85));
  for (let i = 0; i < 5; i++) { const y = .0935 - .0755 * i; flow('oil', [[.135, y, .4], [.19, y, .373], [.2, y, .36]], c => vo(c) * .5, ofl(.6, .8)); }
  for (const [x, z] of [[.163, .677], [.248, .677]]) flow('oil', [[.135, -.203, .655], [x, -.2, z], [x, .08, z]], c => vo(c) * .5, ofl(.85, 1));
  for (const y of CY) flow('oil', [[.2, y + .03, .6], [.27, y + .034, .54], [.285, y + .034, .4], [.25, y + .02, .26]], c => c.oilP > .1 ? .25 : 0, { r: .004, gap: .03 });
  // brake fluid moves only while the pressure changes, then it just pushes
  const press = i => c => .25 + .75 * Math.min(1, (i < 0 ? c.pMC : c.wh[i].p) / 4e6), bf = i => c => (i < 0 ? c.wh[0].dp + c.wh[3].dp : c.wh[i].dp * 1.5) / 6e7;
  flow('brake', P.Brake_piping_HV_ABS_1, bf(-1), { r: .001, gap: .02, show: press(-1) }); flow('brake', P.Brake_piping_HV_ABS_2, bf(-1), { r: .001, gap: .02, show: press(-1) });
  ['FL', 'FR', 'RL', 'RR'].forEach((k, i) => { flow('brake', J('Brake_piping_' + k, 'Brake_hose_' + k, ...(i > 1 ? ['Brake_piping_arm_' + k] : [])), bf(i), { r: .001, gap: .03, show: press(i) }); });
  // refrigerant: hot from the compressor to the condenser, liquid to the bulkhead, cold back through the bottle
  const va = c => c.acOn ? .8 : 0, hot = c => c.acOn ? '#ff9d7a' : '#8f9dff', cold = () => '#6fb6ff', zig = [.60, .52, .44, .36, .32].flatMap((z, i) => i % 2 ? [[.704, -.25, z], [.704, .25, z]] : [[.704, .25, z], [.704, -.25, z]]);
  const idle = () => .3;
  flow('ac', J('Aircon_hose_discharge', [.704, -.25, .6], zig, [.704, -.262, .32]), va, { r: .004, hue: hot, show: idle }); flow('ac', P.Aircon_pipe_liquid, va, { r: .002, hue: () => '#ffd0a0', show: idle });
  flow('ac', J('Aircon_pipe_cabin', [-.69, -.19, .75], [-.69, -.16, .62], [-.69, -.19, .60]), va, { r: .003, hue: cold, show: idle }); flow('ac', J(rev('Aircon_piping_to_evaporator'), 'Aircon_hose_suction'), va, { r: .005, hue: cold, show: idle });
  const air = c => { const t = clamp((c.Tout - 278) / 45, 0, 1); return new THREE.Color().setHSL(.6 - .57 * t, .8, .68); };
  for (const y of [-.36, -.3]) flow('ac', [[-.42, y, .86], [-.6, y, .8], [-.7, y, .72], [-.7, y + .02, .66], [-.69, -.2, .68], [-.66, -.05, .64], [-.75, .02, .72], [-.9, y > -.33 ? .05 : -.05, .86], [-1.2, y > -.33 ? .1 : -.1, .95]], c => c.blower * 1.2, { r: .02, hue: air });
  // blow-by gas from the crankcase goes back to the intake; petrol vapour from the tank through the canister
  flow('vap', J('Hose_breather_block', 'Breather_crankcase'), c => c.blow * 6e3, { r: .003, gap: .02 }); flow('vap', [[.25, .066, .728], [.16, .05, .74], [.06, .0, .745], [.036, -.05, .728]], c => c.pcvM * 600, { r: .003, gap: .02 });
  flow('vap', P.Hose_breather_tank, () => .02, { r: .002, gap: .06, show: () => .35 }); flow('vap', J('Hose_purge', [.35, -.22, .78], [.2, -.24, .83], 'Hose_purge_intake', [.02, -.16, .74]), c => c.purgeF * 3e5, { r: .002, gap: .03 });
  const NP = flows.reduce((a, f) => a + f.N, 0), pp = new Float32Array(NP * 3), pc = new Float32Array(NP * 3), ps = new Float32Array(NP);
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); pg.setAttribute('color', new THREE.BufferAttribute(pc, 3)); pg.setAttribute('size', new THREE.BufferAttribute(ps, 1));
  const pm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, uniforms: { h: { value: 600 } }, vertexShader: 'attribute float size;attribute vec3 color;varying vec3 c;uniform float h;void main(){c=color;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=size<.01?0.:clamp(size*.0085*h/-p.z,3.2,18.);if(size<.01)gl_Position=vec4(2.,2.,2.,1.);}', fragmentShader: 'varying vec3 c;void main(){float d=length(gl_PointCoord-.5)*2.;if(d>1.)discard;gl_FragColor=vec4(mix(vec3(1.),c,smoothstep(.0,.3,d)),1.-smoothstep(.75,1.,d));\n#include <colorspace_fragment>\n}' });
  const dots = new THREE.Points(pg, pm); dots.frustumCulled = false; dots.renderOrder = 9; root.add(dots);
  const lcol = Object.fromEntries(Object.entries(LAYERS).map(([k, v]) => [k, new THREE.Color(v[1])]));
  const pulse = {};                                                  // signals in wires: time since the event, in seconds of the screen
  function drawFlows(simDt, realDt) {
    let k = 0; const w = new THREE.Vector3(), slow = simDt / Math.max(realDt, 1e-6);
    for (const f of flows) {
      const act = on[f.layer]; let v = 0, lit = 0;
      if (f.sig) { const t = pulse[f.sig]; lit = t < .28 ? 1 - t / .28 : 0; f.ph = (f.ph + realDt * .8) % f.L; }
      else {
        v = act ? f.v(car) : 0; if (!isFinite(v)) v = 0;
        const vis = Math.sign(v) * Math.min(Math.abs(v) * slow, .25 + Math.min(1.1, Math.abs(v) * .03 * Math.min(1, slow * 30)));   // never faster than the eye can follow
        f.ph = ((f.ph + vis * realDt) % f.L + f.L) % f.L; f.lit = Math.max(Math.abs(v) > 1e-3 ? 1 : 0, (f.lit || 0) - realDt * 5); lit = f.lit;
      }
      const cc = f.hue ? f.hue.set(f.hueF(car)) : lcol[f.layer], full = f.fill ? f.fill(car) * f.L : 1e9; if (f.show && act) lit = Math.max(lit * .999, f.show(car));
      let j = 1;
      for (let i = 0; i < f.N; i++, k++) {
        if (!act || lit <= .02) { ps[k] = 0; continue; }
        const d = (i / f.N * f.L + f.ph) % f.L; if (d < f.s[j - 1]) j = 1; while (j < f.s.length - 1 && f.s[j] < d) j++;
        if (d > full) { ps[k] = 0; continue; }
        w.lerpVectors(f.V[j - 1], f.V[j], (d - f.s[j - 1]) / (f.s[j] - f.s[j - 1] || 1));
        const q = f.jit[i]; pp[k * 3] = w.x + q[0] * 2 * f.r; pp[k * 3 + 1] = w.y + q[1] * 2 * f.r; pp[k * 3 + 2] = w.z + q[2] * 2 * f.r;
        pc[k * 3] = cc.r; pc[k * 3 + 1] = cc.g; pc[k * 3 + 2] = cc.b; ps[k] = f.size * lit;
      }
    }
    for (const a of ['position', 'color', 'size']) pg.attributes[a].needsUpdate = true;
  }

  // ------------------------------------------------------------------ moving the parts by the calculated state
  const m4 = new THREE.Matrix4(), t1 = new THREE.Matrix4(), t2 = new THREE.Matrix4(), v3 = (a, b, c) => new THREE.Vector3(a, b, c), AY = v3(0, 1, 0), AZ = v3(0, 0, 1);
  const spin = (k, x, y, z, a, ax = AY) => { const o = movers[k]; if (o) o.matrix.makeTranslation(x, y, z).multiply(t1.makeRotationAxis(ax, a)).multiply(t2.makeTranslation(-x, -y, -z)); };
  const VG = { intake: { face: [.237, .5608], tip: [.3, .662], shaft: [.248, .677], s: 1 }, exhaust: { face: [.203, .5608], tip: [.14, .662], shaft: [.163, .677], s: -1 } };
  for (const g of Object.values(VG)) { const dx = g.tip[0] - g.face[0], dz = g.tip[1] - g.face[1]; g.L = Math.hypot(dx, dz); g.d = [dx / g.L, dz / g.L]; g.arm = Math.abs((g.tip[0] - g.shaft[0]) * g.d[1] - (g.tip[1] - g.shaft[1]) * g.d[0]); g.q = new THREE.Quaternion().setFromUnitVectors(AZ, v3(g.d[0], 0, g.d[1])); }
  const Z = [[11, 41], [21, 43], [28, 39], [34, 35], [39, 31]], ang = { in: 0, diff: 0, fan: 0, id: 0, w: [0, 0, 0, 0] }, RI = [.2596, .2950];
  const RA = { alt: .0625 / .0305, ps: .0625 / .0605, ac: .0625 / .0595, wp: .03 / .029 };
  // turn of the driven wheel at which its teeth fall between the teeth of the driving one
  const mesh0 = (p, q, a, b) => { const f = Math.atan2(q[0] - p[0], q[1] - p[1]); return (f + PI) - (.5 + .5 - f * a / (2 * PI)) * 2 * PI / b; };
  const ph = Z.map(([a, b]) => mesh0([CX, CZ], OUT, a, b)), phD = mesh0(OUT, [.04, .26], 16, 73);
  // a hose or rod between two points that both move: turned, and stretched along its length when st is set
  const q4 = new THREE.Quaternion(), a3 = v3(), b3 = v3(), sc = v3(1, 1, 1), E4 = new THREE.Matrix4();
  function seg(A, B, A2, B2, st) {
    a3.subVectors(B, A); b3.subVectors(B2, A2); const k = st ? b3.length() / a3.length() : 1, d = a3.normalize(); q4.setFromUnitVectors(d, b3.normalize());
    const o = new THREE.Matrix4().makeTranslation(A2.x, A2.y, A2.z).multiply(t1.makeRotationFromQuaternion(q4));
    if (st) { q4.setFromUnitVectors(AZ, d); o.multiply(t1.makeRotationFromQuaternion(q4)).multiply(t2.makeScale(1, 1, k)).multiply(E4.makeRotationFromQuaternion(q4.invert())); }
    return o.multiply(t1.makeTranslation(-A.x, -A.y, -A.z));
  }
  const about = (p, ax, a) => new THREE.Matrix4().makeTranslation(p.x, p.y, p.z).multiply(t1.makeRotationAxis(ax, a)).multiply(t2.makeTranslation(-p.x, -p.y, -p.z));
  const put = (k, m) => { const o = movers[k]; if (o) o.matrix.copy(m); }, at = (m, p) => p.clone().applyMatrix4(m);
  // parts that twist: every point is moved separately
  const bent = {};
  function bend(name, val, f) {
    const p = byName[name]; if (!p) return; const o = bent[name] ||= { v: NaN, base: p.mesh.geometry.attributes.position.array.slice(p.gv * 3, (p.gv + p.vn) * 3) };
    if (Math.abs(o.v - val) < 1e-5) return; o.v = val; const at2 = p.mesh.geometry.attributes.position, a = at2.array, q = [0, 0, 0];
    for (let i = 0; i < p.vn; i++) { q[0] = o.base[i * 3]; q[1] = o.base[i * 3 + 1]; q[2] = o.base[i * 3 + 2]; f(q); a[(p.gv + i) * 3] = q[0]; a[(p.gv + i) * 3 + 1] = q[1]; a[(p.gv + i) * 3 + 2] = q[2]; }
    at2.needsUpdate = true;
  }
  const turnY = (q, x, z, a) => { const c = Math.cos(a), s = Math.sin(a), dx = q[0] - x, dz = q[2] - z; q[0] = x + dx * c + dz * s; q[2] = z - dx * s + dz * c; };
  const F = [1, -1].map(s => ({ s, k: s > 0 ? 'FL' : 'FR', low: v3(0, s * .672, .185), king: v3(0, s * -.112, .655).normalize(), ti: v3(-.18, s * .294, .302), te: v3(-.18, s * .59, .314), bi: v3(-.18, s * .236, .3), bo: v3(-.18, s * .38, .302),
    ji: s > 0 ? v3(.0455, .385, .2555) : v3(.038, -.0 + .162, .261), jo: v3(s > 0 ? .0095 : .0035, s * .7, s > 0 ? .3015 : .306), st: v3(0, s * .565, .822), sb: v3(0, s * .588, .642), hb: v3(-.06, s * .56, .6), hc: v3(-.0993, s * .6855, .3596), cb: v3(-.13, s * .62, .62), cc: v3(.026, s * .65, .356) }));
  const Rr = [1, -1].map(s => ({ s, k: s > 0 ? 'RL' : 'RR', piv: v3(-2.2, 0, .33), sb: v3(-2.6, s * .5, .22), st: v3(-2.6, s * .5, .438), db: v3(-2.709, s * .6, .245), dt: v3(-2.709, s * .6, .7), hb: v3(-2.3, s * .52, .425), hc: v3(-2.47, s * .6, .352), ka: v3(-1.568, s * .03, .432), kb: v3(-2.679, s * .68, .2548), cb: v3(-2.28, s * .648, .425), cc: v3(-2.668, s * .668, .3557) }));
  const SWA = v3(-.715, .0525, .40).normalize(), SHA = v3(-.35, .081, .135).normalize(), GL = v3(.54, 0, .84).normalize(), AX = v3(1, 0, 0), sm = { hand: 0, gx: 0, gy: 0, sp: 0 };
  let RB = new THREE.Matrix4(), UU = [];
  function chassis(dt, real) {
    const W = car.wh, e = Math.min(1, real * 12), rk = car.rack; UU = [];
    root.matrix.makeTranslation(-1.106, 0, car.zb).multiply(t1.makeRotationAxis(AY, -car.pit)).multiply(t2.makeRotationAxis(AX, car.rol)).multiply(E4.makeTranslation(1.106, 0, 0));
    sm.sl = (sm.sl || 0) + (Math.atan(car.amb.slope / 100) - (sm.sl || 0)) * e * .5; world.rotation.y = -sm.sl;
    { const c = Math.cos(car.psi), s = Math.sin(car.psi), k = 1 / 3.2; tile.matrix.set(c * k, -s * k, car.X * k, s * k, c * k, car.Y * k + .5, 0, 0, 1); }
    bump.visible = car.bumpX !== null && car.bumpX - car.x < 7.5; bump.position.x = (car.bumpX || 0) - car.x;
    F.forEach((f, i) => {
      const w = W[i], u = w.u, k = f.k, U = about(f.low, f.king, car.dl[i]); U.premultiply(t1.makeTranslation(0, 0, u)); UU[i] = U; put('up' + k, U);
      put('wh' + k, U); movers['wh' + k].matrix.multiply(about(v3(0, 0, .311), AY, ang.w[i]));
      const on2 = clamp(w.p / 4e5, 0, 1); movers['cal' + k].matrix.copy(U).multiply(t1.makeTranslation(0, f.s * .002 * (1 - on2), 0)); movers['pad' + k].matrix.copy(U).multiply(t1.makeTranslation(0, -f.s * .002 * (1 - on2), 0));
      put('arm' + k, about(v3(0, f.s * .33, .18), AX, f.s * Math.asin(u / .345))); put('lnk' + k, t1.makeTranslation(0, 0, .61 * u));
      put('cs' + k, seg(f.st, f.sb, f.st, f.sb.clone().add(v3(0, 0, u)), true));
      const sh = v3(0, -rk, 0); put('tie' + k, seg(f.ti, f.te, f.ti.clone().add(sh), at(U, f.te))); put('rbt' + (f.s > 0 ? 'FL' : 'FR'), seg(f.bi, f.bo, f.bi, f.bo.clone().add(sh), true));
      const jo2 = at(U, f.jo), D = seg(f.ji, f.jo, f.ji, jo2), dir = f.jo.clone().sub(f.ji).normalize().multiplyScalar(f.s); put('dsh' + k, D.multiply(about(f.ji, dir, ang.w[i])));
      put('jin' + k, about(f.ji, AY, ang.w[i])); put('jou' + k, U.clone().multiply(about(f.jo, AY, ang.w[i])));
      put('bh' + k, seg(f.hb, f.hc, f.hb, at(U, f.hc), true)); put('cb' + k, seg(f.cb, f.cc, f.cb, at(U, f.cc), true));
    });
    const ra = [];
    Rr.forEach((f, i) => {
      const w = W[i + 2], a = Math.asin(clamp(w.u / .434, -.3, .3)), k = f.k, R = about(f.piv, AY, a); ra[i] = a; put('ra' + k, R); put('wh' + k, R); movers['wh' + k].matrix.multiply(about(v3(-2.634, 0, .311), AY, ang.w[i + 2]));
      const on2 = clamp(Math.max(w.p / 4e5, sm.hand), 0, 1) * .015; for (const [n2, sg] of [['f', 1], ['r', -1]]) movers['s' + n2 + k].matrix.copy(R).multiply(about(v3(-2.634, 0, .2), AY, sg * on2));
      put('rs' + k, seg(f.st, f.sb, f.st, at(R, f.sb), true)); const db2 = at(R, f.db); put('dt' + k, seg(f.db, f.dt, db2, f.dt)); put('dr' + k, seg(f.dt, f.db, f.dt, db2));
      put('bh' + k, seg(f.hb, f.hc, f.hb, at(R, f.hc), true)); put('cb' + k, seg(f.cb, f.cc, f.cb, at(R, f.cc), true)); put('hc' + k, seg(f.ka, f.kb, f.ka, at(R, f.kb), true));
    });
    const mix = (y, l, r) => { const t = clamp(.5 + y / 1.1, 0, 1); return r + (l - r) * t; };
    bend('Rear_beam', ra[0] + ra[1] * 7.13, q => turnY(q, -2.2, .33, mix(q[1], ra[0], ra[1])));
    { const l = -Math.asin(clamp(W[0].u * .61 / .18, -.6, .6)), r2 = -Math.asin(clamp(W[1].u * .61 / .18, -.6, .6)); bend('Anti_roll_bar', l + r2 * 7.13, q => turnY(q, -.31, .184, mix(q[1], l, r2))); }
    // steering column, levers, clutch release
    put('stw', about(v3(-1.30, .3705, .93), SWA, car.sw)); put('sts', about(v3(-.232, .237, .392), SHA, car.sw)); put('stp', about(v3(-.192, .222, .32), v3(0, .05, .12).normalize(), car.sw));
    sm.hand += (car.hand - sm.hand) * e; put('hbl', about(v3(-1.54, 0, .43), AY, .42 * sm.hand));
    const g = car.shift < 1 && car.shift < .5 ? 0 : car.wantGear, gx = !g ? 0 : g === 1 || g === 3 || g === 5 ? 1 : -1, gy = !g ? 0 : g === 1 || g === 2 ? 1 : g === 3 || g === 4 ? 0 : -1; sm.gx += (gx - sm.gx) * e; sm.gy += (gy - sm.gy) * e;
    put('glv', about(v3(-1.14, 0, .49), AY, .17 * sm.gx).multiply(about(v3(-1.14, 0, .49), AX, -.12 * sm.gy)));
    put('fork', about(v3(0, .21, .43), AX, -.114 * pedC)); put('relb', t1.makeTranslation(0, -.008 * pedC, 0));
    bend('Pressure_plate', pedC, q => { const r = Math.hypot(q[0] - CX, q[2] - CZ); q[1] -= .007 * pedC * clamp((.075 - r) / .04, 0, 1); });
    // starter: the pinion first slides into the ring gear, then turns it
    sm.sp += ((car.cranking ? 1 : 0) - sm.sp) * Math.min(1, dt * 60); if (car.cranking) ang.st = (ang.st || 0) - car.w * 94 / 16 * dt; spin('starmature', .37, 0, .29, ang.st || 0); spin('stpinion', .37, 0, .29, ang.st || 0); movers.stpinion.matrix.premultiply(t1.makeTranslation(0, .026 * sm.sp, 0));
    if (car.pump) ang.fp = (ang.fp || 0) + 500 * dt; spin('fpr', -2.05, .15, 0, ang.fp || 0, AZ); ang.bl = (ang.bl || 0) + car.blower * 75 * dt; spin('blw', -.7, -.31, 0, ang.bl, AZ);
    put('dia', t1.makeTranslation(.03 * pedB, 0, 0));
    // differential: the small gears turn on their pin only when the wheels turn at different speeds
    const mean = (ang.w[0] + ang.w[1]) / 2, dif = (ang.w[0] - ang.w[1]) / 2; spin('sgleft', .04, 0, .26, ang.w[0]); spin('sgright', .04, 0, .26, ang.w[1]);
    for (const [k, s] of [['dpleft', 1], ['dpright', -1]]) { spin(k, .04, 0, .26, mean); movers[k].matrix.multiply(about(v3(.04, .262, .26), AX, s * dif * 1.4)); }
    // wipers
    const wa = (a, max) => -max * (1 - Math.cos(a)) / 2; put('widriver', about(v3(-.175, .62, 1.02), GL, wa(car.wipA, 1.55))); put('wipassenger', about(v3(-.175, .02, 1.02), GL, wa(car.wipA, 1.5))); put('wirear', about(v3(-3.62, 0, 1.03), AX, wa(car.wipRA, 2.1)));
    for (const l of lamps) { const v = l.f(car); l.m.visible = v > .02; l.m.material.opacity = Math.min(1, v); }
    for (const b of belts) { const v = b.v(car) * car.w; b.ph = ((b.ph + v * dt) % b.gap + b.gap) % b.gap; b.marks.forEach((m, i) => { let d = (i * b.gap + b.ph) % b.L, j = 1; while (j < b.s.length - 1 && b.s[j] < d) j++; const A = b.p[j - 1], B = b.p[j], k = (d - b.s[j - 1]) / (b.s[j] - b.s[j - 1] || 1); m.position.set(A[0] + (B[0] - A[0]) * k, b.y, A[1] + (B[1] - A[1]) * k); m.rotation.y = -Math.atan2(B[1] - A[1], B[0] - A[0]); }); }
  }
  // lamps: a soft glow over the real lamp
  const glowT = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(.25, 'rgba(255,255,255,.75)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const lamps = [], lampAt = (x, y, z, size, color, f) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowT, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); m.position.set(x, y, z); m.scale.setScalar(size); m.renderOrder = 10; root.add(m); lamps.push({ m, f }); };
  for (const s of [1, -1]) {
    const bl = c => c.flash && (c.blink === 3 || c.blink === (s > 0 ? 1 : 2)) ? 1 : 0;
    lampAt(.68, s * .56, .79, .5, 0xfff1d0, c => c.key || c.lamps ? c.lamps > 2 ? 1 : c.lamps > 1 ? .75 : 0 : 0); lampAt(.66, s * .47, .8, .16, 0xffffff, c => c.lamps > 0 ? .8 : 0); lampAt(.45, s * .79, .85, .26, 0xff9a1f, bl); lampAt(-.3, s * .875, .8, .12, 0xff9a1f, bl);
    lampAt(-3.55, s * .78, 1.08, .3, 0xff2a1a, c => CarSys.lamp.brake(c) ? 1 : c.lamps > 0 ? .4 : 0); lampAt(-3.53, s * .77, .98, .24, 0xff9a1f, bl); lampAt(-3.52, s * .76, .89, .22, 0xffffff, c => CarSys.lamp.reverse(c) ? .9 : 0);
  }
  lampAt(-3.27, 0, 1.45, .32, 0xff2a1a, c => CarSys.lamp.brake(c) ? 1 : 0);
  // belts: light marks run along the outline of the real belt
  const belts = [['Accessory_belt', .0625], ['Accessory_belt_alternator', .0625], ['Timing_belt', .03]].map(([name, r]) => {
    const p = byName[name], A = p.mesh.geometry.attributes.position.array, q = []; let cx = 0, cz = 0; for (let i = p.gv; i < p.gv + p.vn; i++) q.push([A[i * 3], A[i * 3 + 2]]);
    const ux = [...new Set(q.map(v => v[0].toFixed(4) + '|' + v[1].toFixed(4)))].map(v => v.split('|').map(Number)); for (const v of ux) { cx += v[0] / ux.length; cz += v[1] / ux.length; }
    const bin = new Map(); for (const v of ux) { const a = Math.round(Math.atan2(v[0] - cx, v[1] - cz) * 40), d = Math.hypot(v[0] - cx, v[1] - cz), o = bin.get(a); if (!o || d > o[2]) bin.set(a, [v[0], v[1], d]); }
    const L = [...bin.entries()].sort((a, b) => a[0] - b[0]).map(v => v[1]); L.push(L[0]); const s = [0]; for (let i = 1; i < L.length; i++) s.push(s[i - 1] + Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]));
    const n2 = Math.round(s.at(-1) / .06), g = new THREE.BoxGeometry(.012, p.size[1] * 1.02, .0025), mt = new THREE.MeshBasicMaterial({ color: 0xd8d6d0 }), marks = Array.from({ length: n2 }, () => { const m = new THREE.Mesh(g, mt); root.add(m); m.userData.belt = 1; return m; });
    return { p: L, s, L: s.at(-1), gap: s.at(-1) / n2, y: p.lo[1] + p.size[1] / 2, ph: 0, marks, v: () => r };
  });
  let pedA = 0, pedB = 0, pedC = 0;
  function pose(dt, real) {
    const th = car.th; spin('crank', CX, 0, CZ, th); spin('cam', .185, 0, .649, th / 2);
    spin('alt', .43, 0, .38, th * RA.alt); spin('ps', .43, 0, .225, th * RA.ps); spin('acp', .39, 0, .54, th * RA.ac); spin('ta', .185, 0, .505, th * 1.92); spin('wp', .15, 0, .465, -th * RA.wp); spin('tt', .111, 0, .5615, -th * 1.58);
    spin('oilinner', CX, 0, CZ, th); spin('oilouter', CX + .003, 0, CZ, th * 6 / 7); if (car.acOn) ang.ac = (ang.ac || 0) + car.w * RA.ac * dt; spin('acs', .39, 0, .54, ang.ac || 0);
    car.cyl.forEach((c, i) => {
      const a = c.deg * PI / 180, dz = -CarSim.drop(a), k = i + 1;
      movers['pis' + k].matrix.makeTranslation(0, 0, dz);
      movers['rod' + k].matrix.makeTranslation(CX, 0, PIN + dz).multiply(t1.makeRotationAxis(AY, -Math.asin(G.stroke / 2 * Math.sin(a) / G.rod))).multiply(t2.makeTranslation(-CX, 0, -PIN));
      for (const s of ['intake', 'exhaust']) {
        const g = VG[s], l = s === 'intake' ? c.li : c.le, [dx, dz2] = g.d;
        movers['val' + s + k].matrix.makeTranslation(-dx * l, 0, -dz2 * l);
        spin('rok' + s + k, g.shaft[0], 0, g.shaft[1], g.s * l / g.arm);
        const h = g.L - .046, x = g.face[0] + dx * h, z = g.face[1] + dz2 * h;
        movers['spr' + s + k].matrix.compose(v3(x, 0, z), g.q, v3(1, 1, 1 - l / .036)).multiply(t1.makeRotationFromQuaternion(g.q.clone().invert())).multiply(t2.makeTranslation(-x, 0, -z));
      }
      // gas: colour by temperature and content
      const o = gas[i], hgt = -dz + .001; o.g.scale.z = hgt; const T = c.T, hot = Math.min(1, Math.max(0, (T - 700) / 1900)), mt = o.g.material;
      if (c.fired && c.x > 0 && c.deg < 200 || T > 1100) mt.color.setRGB(1, .28 + .62 * hot, .08 + .5 * hot * hot);
      else if (c.burnt > c.air) mt.color.setRGB(.75, .42, .3);
      else mt.color.setRGB(.45 + .3 * Math.min(1, c.fuel / 2e-5), .72, 1 - .45 * Math.min(1, c.fuel / 2e-5));
      mt.opacity = Math.min(.92, .2 + .45 * hot + .3 * Math.min(1, c.p / 2.5e6));
      const burn = c.fired && c.x > 0 && c.x < .995 && c.deg < 120; o.fl.visible = burn; if (burn) { const r = .004 + .031 * Math.cbrt(c.x); o.fl.scale.set(r, r, Math.min(r, hgt / 2 + .006)); o.fl.position.z = DECK + .008 - Math.min(r, hgt / 2) * .6; o.fl.material.opacity = .9 - .55 * c.x; }
      const ts = pulse['spark' + i]; o.sp.visible = ts < .09; if (o.sp.visible) o.sp.scale.setScalar(1 + 1.6 * Math.random());
      const sq = c.injT > 0 || pulse['inj' + i] < .06; o.inj.visible = sq && car.fuel === 'petrol' && !!on.fuel; o.lpg.visible = sq && car.fuel === 'lpg' && !!on.fuel;
    });
    // gearbox and wheels
    const r = car.ratio(), wIn = r ? car.wi || 0 : car.w * (car.shift < .35 ? 0 : 1); ang.in = (ang.in + wIn * dt) % (2 * PI * 5e4);
    spin('input', CX, 0, CZ, ang.in);
    Z.forEach(([a, b], i) => spin('gear' + (i + 1), OUT[0], 0, OUT[1], ph[i] - ang.in * a / b));
    ang.diff += car.ww * dt; const so = -ang.diff * G.final; for (let i = 0; i < 4; i++) ang.w[i] += car.wh[i].w * dt;
    const inR = car.gear < 0; if (inR) ang.id = mesh0([CX, CZ], RI, 11, 26) - ang.in * 11 / 26;
    movers.revidler.matrix.makeTranslation(RI[0], inR ? 0 : -.012, RI[1]).multiply(t1.makeRotationAxis(AY, ang.id)).multiply(t2.makeTranslation(-RI[0], 0, -RI[1]));
    spin('revgear', OUT[0], 0, OUT[1], inR ? mesh0(RI, OUT, 26, 39) - ang.id * 26 / 39 : so);
    spin('output', OUT[0], 0, OUT[1], so); spin('diff', .04, 0, .26, phD + ang.diff);
    for (const [k, lo, hi] of [['1_2', 1, 2], ['3_4', 3, 4], ['5', 0, 5]]) {
      const o = movers['slv' + k], y = (car.gear === hi ? 1 : car.gear === lo && lo ? -1 : 0) * .006; o.userData.y = (o.userData.y || 0) + (y - (o.userData.y || 0)) * Math.min(1, real * 12); spin('slv' + k, OUT[0], 0, OUT[1], so); o.matrix.premultiply(t1.makeTranslation(0, o.userData.y, 0));
      for (const [g, sg] of [[lo, -1], [hi, 1]]) if (g) { spin('syn' + g, OUT[0], 0, OUT[1], so); movers['syn' + g].matrix.premultiply(t1.makeTranslation(0, Math.max(0, o.userData.y * sg) * sg * .25, 0)); }
    }
    chassis(dt, real);
    if (car.fan) ang.fan += 220 * dt; spin('fan', 0, 0, .47, ang.fan, v3(1, 0, 0));
    spin('plate', .042, .045, .735, Math.max(0, (car.thr - 7) / 78) * PI / 2, AZ);
    const e = Math.min(1, real * 18); pedA += (car.pedal - pedA) * e; pedB += (car.brake - pedB) * e; pedC += (Math.max(car.clutchPedal, car.gear || car.wantGear ? 1 - (car.grip || 0) : 0) - pedC) * e;
    spin('pedaccelerator', -.62, 0, .69, -.24 * pedA); spin('pedbrake', -.63, 0, .8, -.2 * pedB); spin('pedclutch', -.63, 0, .8, -.24 * pedC);
    floor.visible = cam.position.z > .02;
  }

  // ------------------------------------------------------------------ controls
  let car = new CarSim.Car(), rate = 1, dir = 0, floorOn = false, gasDown = false;
  car.setGear(0); car.shift = 1;
  const VIEWS = [
    ['Celé auto', [4.3, 3.9, 2.0], [-1.25, 0, .55], .1, .16, 1, {}], ['Zvenku', [4.4, 3.7, 1.55], [-1.3, 0, .6], 1, 1, 1, {}],
    ['Válce', [.98, -.42, .66], [.22, -.05, .47], 0, .07, 1, { elec: 0, drive: 0 }, 'eng'], ['Ventily', [.62, -.44, .86], [.22, -.06, .6], 0, .07, 1, { elec: 0, drive: 0 }, 'eng'],
    ['Sání', [.95, .75, 1.35], [.2, -.03, .66], .03, .2, 1, { exh: 0, elec: 0, drive: 0 }, 'eng'], ['Elektrika', [1.25, 1.25, 1.55], [.15, .15, .58], .04, .1, 1, { air: 0, exh: 0, fuel: 0, drive: 0 }, 'ele'],
    ['Spojka a převodovka', [.75, 1.05, .72], [.13, .24, .33], 0, .08, 1, { air: 0, exh: 0, fuel: 0, elec: 0 }, 'gbx'], ['Pohon kol', [1.7, 1.35, .75], [.05, .05, .33], .03, .1, 1, { air: 0, exh: 0, fuel: 0, elec: 0 }, 'drv'],
    ['Výfuk', [-1.2, -2.9, -.75], [-1.65, -.1, .25], .04, .2, 1, { air: 0, fuel: 0, elec: 0, drive: 0 }, 'exh'], ['Chlazení', [1.9, -1.3, 1.25], [.3, 0, .5], .03, .12, 1, { air: 0, exh: 0, fuel: 0, elec: 0, drive: 0, cool: 1 }, 'coo'], ['Pedály', [-1.75, .95, .95], [-.7, .36, .6], .05, .2, 1, { air: 0, exh: 0, fuel: 0, drive: 0 }],
    ['Brzdy', [1.5, 2.6, 1.5], [-1.2, 0, .35], 0, .25, 1, { air: 0, exh: 0, fuel: 0, elec: 0, drive: 0, brake: 1 }, 'brk'], ['Přední brzda', [-.62, 1.18, .72], [-.05, .68, .33], 0, .3, 1, { air: 0, exh: 0, fuel: 0, elec: 0, drive: 0, brake: 1 }, 'brk'], ['Zadní brzda', [-2.1, 1.35, .5], [-2.63, .7, .32], 0, .3, 1, { air: 0, exh: 0, fuel: 0, elec: 0, drive: 0, brake: 1 }, 'brk'],
    ['Řízení a pérování', [1.5, 1.7, 1.15], [-.35, .1, .45], 0, .2, 1, { air: 0, exh: 0, fuel: 0, elec: 0, drive: 0, brake: 0 }, 'ste'], ['Řemeny', [1.0, -1.35, .75], [.26, -.2, .43], 0, .12, 1, { air: 0, exh: 0, fuel: 0, elec: 0, drive: 0 }, 'acc'],
    ['Mazání', [.95, -.75, .6], [.2, -.06, .46], 0, .07, .35, { air: 0, exh: 0, fuel: 0, elec: 0, drive: 0, oil: 1 }, 'oil'], ['Klimatizace a topení', [1.3, -1.75, 1.55], [-.1, -.1, .6], 0, .12, 1, { air: 0, exh: 0, fuel: 0, elec: 0, drive: 0, ac: 1 }, 'acc']];
  const HIDE = { ele: /^(Brakes|Front_axle|Rear_axle|Steering|Wheels|LPG|Cooling|Exhaust)$/, drv: /^(LPG|Cooling|Electrics|Engine_control|Fuel_Intake|Ignition|Interior|Steering)$/, exh: /^(LPG|Cooling|Electrics|Engine_control|Brakes|Interior|Steering)$/, coo: /^(Brakes|Front_axle|Rear_axle|Steering|Wheels|LPG|Electrics|Engine_control|Exhaust|Ignition)$/, eng: /^(Brakes|Front_axle|Rear_axle|Steering|Wheels|LPG|Cooling|Electrics|Engine_control|Body|Glass|Interior|Lighting)$/, brk: /^(LPG|Cooling|Electrics|Engine_control|Engine|Clutch_Gearbox|Fuel_Intake|Ignition|Interior|Exhaust|Glass|Lighting|Body)$/, ste: /^(Clutch_Gearbox|LPG|Cooling|Electrics|Engine_control|Engine|Fuel_Intake|Ignition|Exhaust|Glass|Lighting|Body)$/, oil: /^(Brakes|Front_axle|Rear_axle|Steering|Wheels|LPG|Cooling|Electrics|Engine_control|Fuel_Intake|Ignition|Exhaust|Clutch_Gearbox|Body|Glass|Interior|Lighting)$/, acc: /^(Brakes|Front_axle|Rear_axle|Wheels|LPG|Engine_control|Exhaust|Ignition|Lighting|Body|Fuel_Intake)$/, gbx: /^(Brakes|Front_axle|Rear_axle|Steering|Wheels|LPG|Cooling|Electrics|Engine_control|Fuel_Intake|Ignition|Body|Glass|Interior|Lighting)$/ };
  const HIDEN = { brk: /^(Tyre|Wheel_rim|Hubcap|Brake_drum|Inflation)/, ste: /^(?!Steering|Airbag_driver)(Seat|Dash|Glove|Lids|Centre|Rear_bench|Trim|Cover|Airbag|Controls|Instr|Flap|Tyre_FL|Wheel_rim_FL|Hubcap_FL)/, oil: /^(Air_filter|Aircon|Intake)/ }, SHOWN = { brk: /^(Pedal_brake|Pedal_block|Lever_handbrake|Lower_arm|Hose_vacuum)/, eng: /^(Sensor_TDC|Lambda_upper)/ };
  // parts of hidden systems are dropped from the draw list of the merged mesh
  const meshes = pick.map(m => ({ m, full: m.geometry.index.array.slice() }));
  let hid = null;
  function hide(k) {
    if (hid === k) return; hid = k; const r = HIDE[k];
    for (const { m, full } of meshes) {
      const ix = m.geometry.index; ix.array.set(full);
      if (r) for (const p of m.userData.list) if (r.test(p.sys) && !SHOWN[k]?.test(p.name) || HIDEN[k]?.test(p.name)) ix.array.fill(0, p.f0 * 3, p.f0 * 3 + p.inn);
      ix.needsUpdate = true;
    }
    for (const b of belts) for (const m of b.marks) m.visible = !r || !r.test('Engine');
  }
  let fly = null, vNow = 0;
  function view(i, jump) {
    const [, a, b, bo, ca, re, lay, h] = VIEWS[i]; vNow = i; const k = Math.max(1, .95 / Math.min(cam.aspect, 1.2) * (cam.aspect < 1 ? 1 : .8)), B = v3(...b), Q = v3(...a).sub(B).multiplyScalar(cam.aspect < 1.15 ? Math.min(1.9, 1.15 / cam.aspect) : 1).add(B);
    hide(h || null); [['oBody', 'body', bo], ['oCase', 'case', ca], ['oRest', 'rest', re]].forEach(([id, kk, v]) => { $('#' + id).value = v; opacity(kk, v); });
    Object.assign(on, { air: 1, fuel: 1, elec: 1, exh: 1, cool: 0, drive: 1, oil: 0, brake: 0, ac: 0, vap: 0 }, lay); syncLayers();
    if (jump || matchMedia('(prefers-reduced-motion:reduce)').matches) { cam.position.copy(Q); orbit.target.copy(B); } else fly = { t: 0, a: cam.position.clone(), b: orbit.target.clone(), Q, B };
    document.querySelectorAll('#views button').forEach((e, j) => e.setAttribute('aria-pressed', i === j));
  }
  $('#views').innerHTML = VIEWS.map((v, i) => `<button data-i="${i}">${v[0]}</button>`).join('');
  $('#views').onclick = e => { const b = e.target.closest('button'); if (b) view(+b.dataset.i); };
  $('#layers').innerHTML = Object.entries(LAYERS).map(([k, v]) => `<label><input type="checkbox" id="l_${k}"><i style="background:${v[1]}"></i>${v[0]}</label>`).join('');
  const syncLayers = () => Object.keys(LAYERS).forEach(k => $('#l_' + k).checked = !!on[k]);
  $('#layD').open = innerWidth > 820 && innerHeight > 860; $('#swD').open = innerWidth <= 820 || innerHeight > 1000;
  $('#layers').onchange = e => { on[e.target.id.slice(2)] = e.target.checked ? 1 : 0; };
  for (const [id, k] of [['oBody', 'body'], ['oCase', 'case'], ['oRest', 'rest']]) $('#' + id).oninput = e => opacity(k, +e.target.value);
  const SP = [[1, 'Naživo'], [.1, '10× pomaleji'], [.02, '50×'], [.004, '250×'], [.002, '500×'], [0, 'Zastavit']];
  $('#speeds').innerHTML = SP.map(s => `<button data-r="${s[0]}">${s[1]}</button>`).join('');
  $('#speeds').onclick = e => { const b = e.target.closest('button'); if (b) setRate(+b.dataset.r); };
  const setRate = r => { rate = r; document.querySelectorAll('#speeds button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.r === r)); };
  $('#bar').innerHTML = '<button id="org" aria-pressed="false">Co je ověřené</button><button id="cold">Studený motor</button><button id="reset">Znovu</button>';
  $('#gears').innerHTML = [['a', 'Řadí samo'], [0, 'N'], [1, '1'], [2, '2'], [3, '3'], [4, '4'], [5, '5'], [-1, 'R']].map(g => `<button data-g="${g[0]}">${g[1]}</button>`).join('');
  $('#gears').onclick = e => { const g = e.target.closest('button')?.dataset.g; if (g === undefined) return; if (g === 'a') { car.autoShift = !car.autoShift; if (car.autoShift && !car.wantGear) car.setGear(1); } else { car.autoShift = false; car.setGear(+g); } };
  $('#key').onclick = () => { if (car.running || car.cranking) car.stop(); else { if (!rate) setRate(1); car.start(); } };
  $('#fuel').onclick = () => { car.fuelType = car.fuelType === 'lpg' ? 'petrol' : 'lpg'; };
  const KEEP = ['fuelType', 'lamps', 'blink', 'wip', 'wipR', 'ac', 'heat', 'blower'];
  function fresh(o) { const p = car; car = new CarSim.Car(o); for (const k of KEEP) car[k] = p[k]; car.amb.slope = p.amb.slope; if (car.amb.slope) car.hand = 1; car.setGear(0); car.shift = 1; floorOn = false; gasSet(0); hist.length = 0; bch = null; Object.values(scopeD).forEach(d => d.fill(NaN)); setRate(1); $('#steerR').value = 0; sync(); }
  $('#reset').onclick = () => fresh({}); $('#cold').onclick = () => { fresh({ warm: false }); car.start(); };
  $('#org').onclick = () => { const v = !byOrigin; recolor(v); $('#org').setAttribute('aria-pressed', v); $('#orgL').hidden = !v; };
  // switches of the car
  const sync = () => { $('#hand').setAttribute('aria-pressed', !!car.hand); $('#acB').setAttribute('aria-pressed', !!car.ac); for (const [id, k] of [['lampS', 'lamps'], ['blinkS', 'blink'], ['wipS', 'wip'], ['blowS', 'blower']]) $('#' + id).value = car[k]; $('#slopeS').value = car.amb.slope; $('#heatR').value = car.heat * 100; };
  $('#hand').onclick = () => { car.hand = car.hand ? 0 : 1; sync(); };
  $('#acB').onclick = () => { car.ac = !car.ac; if (car.ac && !car.blower) car.blower = 2; sync(); };
  for (const [id, k] of [['lampS', 'lamps'], ['blinkS', 'blink'], ['blowS', 'blower']]) $('#' + id).onchange = e => { car[k] = +e.target.value; };
  $('#wipS').onchange = e => { car.wip = +e.target.value; car.wipR = car.wip ? 1 : 0; };
  $('#slopeS').onchange = e => { car.amb.slope = +e.target.value; }; $('#heatR').oninput = e => { car.heat = e.target.value / 100; };
  $('#steerR').oninput = e => { car.steer = -e.target.value / 100; }; $('#straight').onclick = () => { car.steer = 0; $('#steerR').value = 0; };
  $('#bumpB').onclick = () => { if (car.bumpX === null) car.bumpX = car.x + Math.max(1.2, Math.min(6, car.v * .5)); };
  const steerKey = v => { car.steer = v; $('#steerR').value = -v * 100; };
  function gasSet(v) { car.pedal = v; $('#gasR').value = v * 100; $('#gasV').textContent = `Plyn ${Math.round(v * 100)} %`; $('#gas').classList.toggle('on', v > .5); $('#floor').setAttribute('aria-pressed', floorOn); }
  const hold = (el, f) => { el.addEventListener('pointerdown', e => { e.preventDefault(); el.setPointerCapture(e.pointerId); f(1); }); for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(t, () => f(0)); el.addEventListener('keydown', e => { if (e.key === ' ' && !e.repeat) { e.preventDefault(); f(1); } }); el.addEventListener('keyup', e => { if (e.key === ' ') f(0); }); el.oncontextmenu = e => e.preventDefault(); };
  hold($('#gas'), v => { if (v) gasDown = true; else if (!gasDown) return; else gasDown = false; floorOn = false; gasSet(v); });
  hold($('#brake'), v => { car.brake = v * .7; $('#brake').classList.toggle('on', !!v); });
  hold($('#clutch'), v => { car.clutchPedal = v; $('#clutch').classList.toggle('on', !!v); });
  $('#floor').onclick = () => { floorOn = !floorOn; gasSet(floorOn ? 1 : 0); };
  $('#gasR').oninput = e => { floorOn = false; gasSet(e.target.value / 100); };
  addEventListener('keydown', e => { if (e.target.closest('input,button,summary,select')) return; if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); steerKey(e.key === 'ArrowLeft' ? .6 : -.6); } if (e.key === 'ArrowUp' && !e.repeat) { e.preventDefault(); floorOn = false; gasSet(1); } if (e.key === 'ArrowDown') { e.preventDefault(); car.brake = .7; $('#brake').classList.add('on'); } });
  addEventListener('keyup', e => { if (e.target.closest('input')) return; if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') steerKey(0); if (e.key === 'ArrowUp') gasSet(0); if (e.key === 'ArrowDown') { car.brake = 0; $('#brake').classList.remove('on'); } });

  // ------------------------------------------------------------------ clicking a part
  const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(); let sel = null, glow = null, down = null;
  const info = p => { for (const r of PARTS) { const m = p.name.match(r[0]); if (m) return { t: r[1].replace('$1', m[1]), d: r[2], f: r[3], s: r[4], m }; } const q = PLAIN.find(r => r[0].test(p.name)), w = p.name.match(/_(FL|FR|RL|RR|left|right)(?=_|$)/), W = { FL: ', vlevo vpředu', FR: ', vpravo vpředu', RL: ', vlevo vzadu', RR: ', vpravo vzadu', left: ', vlevo', right: ', vpravo' };
    return { t: (q ? q[1] : 'Drobný díl') + (w ? W[w[1]] : ''), d: `${q ? q[2] + ' ' : ''}Patří do systému: ${SYSTEM[p.sys] || p.sys}.`, f: null, s: 'V této simulaci nemá vlastní výpočet.' }; };
  // own ray test: first the boxes of all parts, then triangles only of the parts that were hit
  const inv = new THREE.Matrix4(), lr = new THREE.Ray(), bx = new THREE.Box3(), A3 = v3(), B3 = v3(), C3 = v3(), H3 = v3();
  function hit(e) {
    const b = renderer.domElement.getBoundingClientRect(); mouse.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2); ray.setFromCamera(mouse, cam);
    let best = null;
    for (const mesh of pick) {
      const o = op[mesh.userData.kind]; if (!mesh.visible || o < .05) continue;
      const rank = o > .5 ? 0 : mesh.userData.kind === 'case' ? 1 : 2; if (best && rank > best.rank) continue;
      lr.copy(ray.ray).applyMatrix4(inv.copy(mesh.matrixWorld).invert());
      const P = mesh.geometry.attributes.position.array, I = mesh.geometry.index.array;
      for (const p of mesh.userData.list) {
        bx.min.fromArray(p.lo); bx.max.set(p.lo[0] + p.size[0], p.lo[1] + p.size[1], p.lo[2] + p.size[2]);
        if (!lr.intersectBox(bx, H3)) continue;
        for (let i = p.f0 * 3, n2 = i + p.inn; i < n2; i += 3) {
          if (I[i] === I[i + 1]) continue;
          A3.fromArray(P, I[i] * 3); B3.fromArray(P, I[i + 1] * 3); C3.fromArray(P, I[i + 2] * 3);
          if (!lr.intersectTriangle(A3, B3, C3, false, H3)) continue;
          const d = H3.distanceTo(lr.origin); if (!best || rank < best.rank || d < best.d) best = { p, o: mesh, d, rank };
        }
      }
    }
    return best;
  }
  const drop = () => { if (glow) { glow.parent.remove(glow); glow.geometry.dispose(); glow = null; } sel = null; $('#part').hidden = true; };
  function choose(h) {
    drop(); if (!h || !h.p) return; const f0 = h.p.f0; sel = info(h.p); glow = new THREE.Mesh(geometry([h.p], false), new THREE.MeshBasicMaterial({ color: 0xff4b33, transparent: true, opacity: .55, depthTest: false })); h.p.f0 = f0; glow.renderOrder = 8; h.o.parent.add(glow);
    $('#part').hidden = false; $('#pName').textContent = sel.t; $('#pText').textContent = sel.d; $('#pSrc').textContent = sel.s; $('#pOrg').innerHTML = `<i style="background:${ORG[h.p.og]}"></i>${ORIGIN[h.p.og]}`; $('#live').textContent = sel.f ? sel.f(car, sel.m) : ''; if (innerWidth > 820) $('aside').scrollTop = 0;
  }
  $('#pClose').onclick = drop;
  const el = renderer.domElement, tag = $('#tag'); let hv = 0;
  el.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; fly = null; tag.style.display = 'none'; });
  el.addEventListener('pointerup', e => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 6) choose(hit(e)); down = null; });
  el.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' || down || performance.now() - hv < 90) return; hv = performance.now(); const h = hit(e); tag.style.display = h && h.p ? 'block' : 'none'; if (h && h.p) { tag.textContent = info(h.p).t; const b = stage.getBoundingClientRect(), x = e.clientX - b.left; tag.style.left = Math.min(x + 14, b.width - 200) + 'px'; tag.style.top = e.clientY - b.top + 16 + 'px'; } });
  el.addEventListener('pointerleave', () => tag.style.display = 'none');

  // ------------------------------------------------------------------ dials, charts, texts
  const fit = c => { const r = Math.min(devicePixelRatio, 2), w = c.clientWidth, h = c.clientHeight; if (c.width !== Math.round(w * r) || c.height !== Math.round(h * r)) { c.width = w * r; c.height = h * r; } const x = c.getContext('2d'); x.setTransform(r, 0, 0, r, 0, 0); x.clearRect(0, 0, w, h); return [x, w, h]; };
  function dial(x, cx, cy, R, val, max, step, lab, unit, a0, a1, flat) {
    const g = x.createLinearGradient(cx - R, cy - R, cx + R, cy + R); g.addColorStop(0, '#f1f1f1'); g.addColorStop(.45, '#6f7073'); g.addColorStop(1, '#d6d6d6');
    x.fillStyle = g; x.beginPath(); x.arc(cx, cy, R, 0, 7); x.fill(); x.fillStyle = '#0c0c0d'; x.beginPath(); x.arc(cx, cy, R * .91, 0, 7); x.fill();
    if (max) {
      x.strokeStyle = x.fillStyle = '#f0efec'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `500 ${R * .165}px Barlow,sans-serif`;
      const N = max / step * 2; for (let i = 0; i <= N; i++) { const a = a0 + (a1 - a0) * i / N, b = i % 2; x.lineWidth = b ? 1 : 1.8; x.beginPath(); x.moveTo(cx + Math.cos(a) * R * .85, cy + Math.sin(a) * R * .85); x.lineTo(cx + Math.cos(a) * R * (b ? .79 : .75), cy + Math.sin(a) * R * (b ? .79 : .75)); x.stroke(); if (!b && lab(i / 2 * step) !== '') x.fillText(lab(i / 2 * step), cx + Math.cos(a) * R * .59, cy + Math.sin(a) * R * .59); }
      x.font = `${R * .15}px Barlow,sans-serif`; x.fillText(unit, cx, cy - R * .28);
      const a = a0 + (a1 - a0) * clamp(val / max, 0, 1.03); x.strokeStyle = '#ff4b33'; x.lineWidth = R * .05; x.lineCap = 'round'; x.beginPath(); x.moveTo(cx - Math.cos(a) * R * .15, cy - Math.sin(a) * R * .15); x.lineTo(cx + Math.cos(a) * R * .77, cy + Math.sin(a) * R * .77); x.stroke(); x.fillStyle = '#48484a'; x.beginPath(); x.arc(cx, cy, R * .12, 0, 7); x.fill();
    }
  }
    let nR = 0, nV = 0;
  function dash() {
    const [x, w, h] = fit($('#dash')), R = h * .5, r = h * .42, s = .72 * PI;
    nR += (car.rpm - nR) * .3; nV += (car.kmh - nV) * .3;
    dial(x, r + 2, h * .56, r, nR / 1000, 7, 1, v => v, 'x1000', PI - .5, 2 * PI - .5 + .25);
    dial(x, w - r - 2, h * .56, r, 0, 0);
    dial(x, w / 2, R, R, nV, 210, 20, v => v === 0 ? '' : v % 40 === 20 ? v : '', 'km/h', PI - .45, 2 * PI + .45);
    const lx = w - 2 * r + R * .02 + 4, lw = r * 1.36, ly = h * .56 - r * .36; x.fillStyle = '#5b1408'; x.fillRect(lx, ly, lw, r * .86); x.fillStyle = '#ff6a45'; x.textAlign = 'right'; x.textBaseline = 'middle';
    x.font = `600 ${r * .31}px "Barlow Semi Condensed",sans-serif`; x.fillText(car.shift < 1 ? '…' : car.gear < 0 ? 'R' : car.gear || 'N', lx + lw - 6, ly + r * .22); x.font = `500 ${r * .25}px "Barlow Semi Condensed",sans-serif`; x.fillText(`${n(car.cool - 273)} °C`, lx + lw - 6, ly + r * .6); x.textAlign = 'left'; x.fillText(car.fuel === 'lpg' ? 'LPG' : 'benzin', lx + 5, ly + r * .6 - r * .37);
  }
  const scopeD = car.cyl.map(() => new Float32Array(361).fill(NaN)), hist = [];
  let top = 20;
  function scope() {
    const [x, w, h] = fit($('#scope')), L = 34, B = h - 22; let mx = 8; scopeD.forEach(d => d.forEach(v => { if (v > mx) mx = v; })); { const T = Math.max(10, Math.ceil(mx / 10) * 10); top = T > top ? T : top + (T - top) * .1; }
    x.font = '13px Barlow,sans-serif'; x.fillStyle = '#9c9c9c'; x.strokeStyle = '#303030'; x.lineWidth = 1; x.textAlign = 'right'; x.textBaseline = 'middle';
    const st = top > 50 ? 20 : top > 24 ? 10 : 5; for (let v = 0; v <= top; v += st) { const y = B - v / top * (B - 8); x.beginPath(); x.moveTo(L, y); x.lineTo(w, y); x.stroke(); x.fillText(v, L - 6, y); }
    x.textAlign = 'center'; [0, 180, 360, 540, 720].forEach((d, i) => x.fillText(d + '°', clamp(L + d / 720 * (w - L), L + 8, w - 14), h - 8));
    const now = (car.th * 180 / PI % 720 + 720) % 720;
    scopeD.forEach((d, c) => { x.strokeStyle = ccol[c]; x.lineWidth = 2; x.beginPath(); let up = 1; for (let i = 0; i <= 360; i++) { if (isNaN(d[i])) { up = 1; continue; } const X = L + i / 360 * (w - L), Y = B - d[i] / top * (B - 8); up ? x.moveTo(X, Y) : x.lineTo(X, Y); up = 0; } x.stroke(); });
    x.strokeStyle = '#f4f2ef'; x.lineWidth = 1; const X = L + now / 720 * (w - L); x.beginPath(); x.moveTo(X, 4); x.lineTo(X, B); x.stroke();
  }
  const TR = [['Plyn', '%', 100, c => c.pedal * 100], ['Klapka', '%', 100, c => c.thr], ['Tlak v sání', 'kPa', 105, c => c.map], ['Moment motoru', 'Nm', 120, c => c.tq, -40], ['Otáčky', '/min', 6500, c => c.rpm]];
  function trend() {
    const [x, w, h] = fit($('#trend')), H = h / TR.length; if (!hist.length) return; const tn = hist.at(-1)[0];
    TR.forEach((r, i) => { const y0 = i * H + 21, y1 = (i + 1) * H - 5, lo = r[4] || 0, Y = v => y1 - (clamp(v, lo, r[2]) - lo) / (r[2] - lo) * (y1 - y0); x.strokeStyle = '#383838'; x.lineWidth = 1; x.beginPath(); x.moveTo(0, Y(0)); x.lineTo(w, Y(0)); x.stroke(); x.font = '14px Barlow,sans-serif'; x.textBaseline = 'alphabetic'; x.fillStyle = '#b9b5af'; x.textAlign = 'left'; x.fillText(r[0], 0, i * H + 14); x.fillStyle = '#f4f2ef'; x.textAlign = 'right'; x.fillText(`${n(hist.at(-1)[i + 1])} ${r[1]}`, w, i * H + 14); x.strokeStyle = '#f4f2ef'; x.lineWidth = 1.8; x.beginPath(); hist.forEach((q, k) => { const X = w - (tn - q[0]) / 10 * w; k ? x.lineTo(X, Y(q[i + 1])) : x.moveTo(X, Y(q[i + 1])); }); x.stroke(); });
  }
  const UP = [['shift', v => v ? `Nejdřív se dořadil ${v}. stupeň a sepnula spojka` : 'Nejdřív se dokončilo vyřazení'], ['pedal', () => 'Pedál jde dolů, snímač to hlásí řídicí jednotce'], ['move', () => 'Motorek začal otáčet škrticí klapkou'], ['dose', () => 'Jednotka poslala vstřikovačům dávku navíc'], ['fire', v => `Válec ${v.cyl} zapálil první silnější náplň, má ${n(v.air, 1)}× víc vzduchu`], ['map', v => `Sání se zaplnilo vzduchem na ${n(v)} kPa`], ['open', v => `Klapka je tam, kde ji jednotka chce mít: ${n(v)} %`], ['torque', v => `Motor táhne momentem ${n(v)} Nm`], ['wheels', v => `Přední kola tlačí auto silou ${n(v)} N`], ['speed', v => car.gear ? `Auto zrychlilo o první km/h, na ${n(v)}` : `Motor se roztočil na ${n(v)} ot./min`]];
  const DN = [['pedal', () => 'Pedál puštěn'], ['cut', v => `Vstřik vypnut při ${n(v)} ot./min, motor nebere palivo`], ['brake', v => `Motor začal brzdit, ${n(v)} Nm`], ['vacuum', v => `V sání vznikl podtlak, ${n(v)} kPa`], ['close', v => `Klapka přivřená na ${n(v)} %`]];
  const BR = [['pedal', () => 'Noha tlačí na pedál, rozsvítí se brzdová světla'], ['boost', v => `Posilovač přidal vlastní sílu ${n(v)} N, bere si ji z podtlaku v sání`], ['touch', () => 'Tlak v kapalině přitiskl přední destičky na kotouče'], ['rear', () => 'Válečky roztáhly čelisti v zadních bubnech'], ['press', v => `Tlak v brzdách je ${n(v)} bar`], ['slow', v => `Auto zpomaluje ${n(v, 1)} m/s², příď klesla a zatížila přední kola`], ['abs', v => `ABS: ${v} se začalo blokovat, jednotka pustila tlak`], ['stop', v => `Auto stojí, ujelo ${n(v, 1)} m`]];
  let bch = null, bWas = 0;
  function brakeChain() {
    if (car.brake > .05 && bWas <= .05) bch = { t0: car.t, x0: car.x, v0: Math.abs(car.v), items: [], done: {}, brake: 1 }; bWas = car.brake;
    const b = bch; if (!b || car.brake < .05) return; const add = (k, v) => { if (!b.done[k]) { b.done[k] = 1; b.items.push({ id: k, ms: (car.t - b.t0) * 1000, v }); } }, W = car.wh;
    add('pedal'); if (car.assist > 300) add('boost', car.assist); if (W[0].p > 1e5) add('touch'); if (W[2].p > 1.5e5) add('rear'); if (W[0].p > 3e6 && Math.abs(W[0].dp) < 4e7) add('press', W[0].p / 1e5);
    if (b.v0 > 1) { if (Math.abs(car.acc) > 3) add('slow', Math.abs(car.acc)); const i = W.findIndex(q => q.abs === 2); if (i >= 0) add('abs', ['levé přední kolo', 'pravé přední kolo', 'levé zadní kolo', 'pravé zadní kolo'][i]); if (Math.abs(car.v) < .05) add('stop', Math.abs(car.x - b.x0)); }
  }
  let shown = null, cnt = -1;
  function chain() {
    const c = bch && (!car.chain || bch.t0 > car.chain.t0) ? bch : car.chain; if (c === shown && (!c || c.items.length === cnt)) return;
    const S = c?.brake ? BR : !c || c.up ? UP : DN; $('#chT').textContent = c?.brake ? 'Co se stane po sešlápnutí brzdy' : c && !c.up ? 'Co se stalo po puštění plynu' : 'Co se stane po sešlápnutí';
    if (!c) { $('#chain').innerHTML = '<li class="wait"><b></b><span>Nastartuj a sešlápni plyn nebo brzdu. Tady uvidíš, co se stalo a za kolik tisícin sekundy.</span></li>'; }
    else { const T = Object.fromEntries(S), rest = S.filter(s => !c.done[s[0]] && s[0] !== 'pedal' && !(s[0] === 'wheels' && !car.gear)); $('#chain').innerHTML = c.items.map((i, k) => `<li class="${k >= cnt || c !== shown ? 'new' : ''}"><b>${n(i.ms)} ms</b><span>${T[i.id](i.v)}</span></li>`).join('') + ''; }
    shown = c; cnt = c ? c.items.length : 0;
  }
  $('#cyls').innerHTML = [1, 2, 3, 4].map(i => `<div><b><i style="background:${ccol[i - 1]}"></i>${i}</b><span id="cy${i}"></span></div>`).join('');
  const wh4 = f => c => c.wh.map(f).join(' / ');
  const VALS = ['Motor', ['Moment motoru', c => n(c.tq) + ' Nm'], ['Výkon', c => n(c.tq * c.w / 1000, 1) + ' kW'], ['Tlak v sání', c => n(c.map) + ' kPa'], ['Škrticí klapka', c => n(c.thr, 1) + ' %'], ['Nasávaný vzduch', c => n(c.airRate * 3600) + ' kg/h'], ['Doba vstřiku', c => c.cut || !c.running && !c.cranking ? 'vypnuto' : n(c.inj, 1) + ' ms'], ['Předstih zážehu', c => n(c.adv, 1) + '°'], ['Spotřeba', c => c.kmh > 8 ? n(c.fuelRate / (c.fuel === 'lpg' ? .54 : .745) / c.v * 1e5, 1) + ' l/100 km' : n(c.fuelRate / (c.fuel === 'lpg' ? .54 : .745) * 3600, 1) + ' l/h'], ['Palivo podle lambda sondy', c => c.closed ? (c.trim > 0 ? '+' : '') + n(c.trim * 100, 1) + ' %' : 'neřídí se'], ['Přední lambda sonda', c => n(c.lamS, 2) + ' V'], ['Spaliny ve svodech', c => n(c.Te - 273) + ' °C'], ['Katalyzátor', c => n(c.Tcat - 273) + ' °C'], ['Klepání', c => c.kret > .1 ? `předstih ubrán o ${n(c.kret, 1)}°` : 'žádné'],
    ['Tlak oleje', c => n(c.oilP, 1) + ' bar'], ['Plyny kolem pístů', c => n(c.blow * 6e4, 1) + ' g/min'], ['Páry z nádrže do motoru', c => c.purgeF > 1e-7 ? n(c.purgeF * 6e4, 1) + ' g/min' : 'zavřeno'], 'Elektrika a teplo', ['Napětí', c => n(c.V, 1) + ' V'], ['Baterie', c => (c.I.bat > 0 ? '+' : '') + n(c.I.bat || 0) + ' A'], ['Odběr auta', c => c.key ? n(c.I.load || 0) + ' A' : 'jen klidový'], ['Chladicí kapalina', c => n(c.cool - 273) + ' °C'], ['Vzduch z topení', c => c.blower ? n(c.Tout - 273) + ' °C' : 'ventilátor stojí'], ['Klimatizace', c => c.acOn ? `${n(c.pLo / 1e5, 1)} / ${n(c.pHi / 1e5, 1)} bar` : c.ac ? 'kompresor odpojen' : 'vypnuta'],
    'Brzdy a jízda', ['Tah předních kol', c => n(c.Fx || 0) + ' N'], ['Podtlak v posilovači', c => n((c.amb.p - c.pb) / 1000) + ' kPa'], ['Tlak v brzdách vpředu', c => n(c.wh[0].p / 1e5) + ' bar'], ['Tlak v brzdách vzadu', c => n(c.wh[2].p / 1e5) + ' bar'], ['ABS', c => c.absOn ? 'zasahuje' : 'čeká'], ['Kotouče / bubny', c => `${n(c.wh[0].T - 273)} / ${n(c.wh[2].T - 273)} °C`], ['Volant', c => Math.abs(c.sw) < .02 ? 'rovně' : n(Math.abs(c.sw) * 57.3) + '° ' + (c.sw > 0 ? 'vlevo' : 'vpravo')], ['Tlak posilovače řízení', c => n(c.psP / 1e5) + ' bar'], ['Váha na předních kolech', c => `${n(c.wh[0].N / 9.81)} / ${n(c.wh[1].N / 9.81)} kg`], ['Váha na zadních kolech', c => `${n(c.wh[2].N / 9.81)} / ${n(c.wh[3].N / 9.81)} kg`]];
  $('#vals').innerHTML = VALS.map((v, i) => typeof v === 'string' ? `<tr><th colspan="2">${v}</th></tr>` : `<tr><td>${v[0]}</td><td id="v${i}"></td></tr>`).join('');
  let logH = '';
  function texts() {
    VALS.forEach((v, i) => { if (typeof v !== 'string') $('#v' + i).textContent = v[1](car); }); { const l = car.log.slice(-4).reverse().map(q => `<li><b>${n(q.t, 1)} s</b><span>${q.s}</span></li>`).join(''); if (l !== logH) $('#log').innerHTML = logH = l; } car.cyl.forEach((c, i) => $('#cy' + (i + 1)).textContent = `${phase(c).split(' (')[0]} ${n(c.p / 1e5, c.p < 1e6 ? 1 : 0)} bar`);
    if (sel && sel.f) $('#live').textContent = sel.f(car, sel.m);
    const k = $('#key'); k.textContent = car.cranking ? 'Startuje' : car.running ? 'Vypnout motor' : car.key ? 'Zhasl, nastartovat' : 'Nastartovat'; k.setAttribute('aria-pressed', !!(car.running || car.cranking)); const f = $('#fuel'); f.setAttribute('aria-pressed', car.fuelType === 'lpg'); f.textContent = car.fuelType === 'lpg' ? (car.fuel === 'lpg' ? 'Jede na LPG' : 'Čeká na LPG') : 'Jet na LPG';
    document.querySelectorAll('#gears button').forEach(b => b.setAttribute('aria-pressed', b.dataset.g === 'a' ? !!car.autoShift : +b.dataset.g === car.wantGear)); chain();
  }

  // ------------------------------------------------------------------ main loop
  const size = () => { const w = stage.clientWidth, h = stage.clientHeight; renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); pm.uniforms.h.value = h * renderer.getPixelRatio(); };
  new ResizeObserver(() => { const a = cam.aspect; size(); if (Math.abs(a - cam.aspect) > .25) view(vNow, true); }).observe(stage); size();
  const spk = car.cyl.map(() => -1), dose = car.cyl.map(() => 0); for (let i = 0; i < 4; i++) pulse['spark' + i] = pulse['inj' + i] = 9; pulse.pedal = 9;
  let last = performance.now(), fr = 0, fu = 0, lp = 0;
  function sim(dt) {
    const N = Math.max(1, Math.ceil(car.w * dt / (4 * PI / 180)));     // look at the state at least every 4 degrees
    for (let i = 0; i < N; i++) {
      const f = car.fuelUsed; car.step(dt / N); brakeChain(); fu += car.fuelUsed - f;
      const d = (car.th * 180 / PI % 720 + 720) % 720 / 2 | 0;
      car.cyl.forEach((c, k) => {
        const a = scopeD[k]; let j = c.sd ?? d; while (j !== d) { j = (j + 1) % 360; a[j] = c.p / 1e5; } c.sd = d; a[360] = a[0];
        if (c.spark > spk[k]) { if (car.key && c.spark > 0) { pulse['spark' + k] = 0; pulse['spark' + [3, 2, 1, 0][k]] = Math.min(pulse['spark' + [3, 2, 1, 0][k]], .1); } spk[k] = c.spark; } if (c.spark < spk[k]) spk[k] = c.spark;
        if (c.injT > 0) pulse['inj' + k] = 0;
      });
    }
    car.fuelRate += (fu / Math.max(dt, 1e-9) - car.fuelRate) * Math.min(1, dt * 5); fu = 0;
    if (!hist.length || car.t - hist.at(-1)[0] > .02 || car.t < hist.at(-1)[0]) { hist.push([car.t, ...TR.map(r => r[3](car))]); while (hist[0][0] < car.t - 10) hist.shift(); }
  }
  function frame(now) {
    requestAnimationFrame(frame); const real = Math.min(.05, (now - last) / 1000); last = now; const dt = real * rate;
    for (const k in pulse) pulse[k] += real; if (Math.abs(car.pedal - lp) > .01) { pulse.pedal = 0; lp = car.pedal; }
    if (dt > 0) sim(dt);
    if (fly) { fly.t = Math.min(1, fly.t + real / .9); const e = fly.t * fly.t * (3 - 2 * fly.t); cam.position.lerpVectors(fly.a, fly.Q, e); orbit.target.lerpVectors(fly.b, fly.B, e); if (fly.t === 1) fly = null; }
    pose(dt, real); drawFlows(dt, real); orbit.update(); renderer.render(scene, cam); dash();
    if (++fr % 3 === 0) scope(); if (fr % 6 === 0) { texts(); trend(); }
  }
  setRate(1); view(0, true); sync(); texts(); pose(0, 0); $('#load').remove();
  window.DACIA = { get car() { return car; }, view, setRate, gasSet, sim, renderer, pick, movers };
  requestAnimationFrame(frame);
})();
