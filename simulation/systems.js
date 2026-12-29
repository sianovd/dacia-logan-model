/* Everything around the engine: brakes, steering, suspension, tyres, oil, crankcase and tank vapours, air conditioning,
   heating, lights, wipers, immobiliser. engine.js calls it. Loaded before engine.js; runs in the browser and in Node.

   KNOWN: wheelbase, track, wheel size, weight; places of the parts from the Blender model.
   ESTIMATE: everything else (cylinder sizes, spring rates, damping, tyre grip, pump sizes, currents, pressures). The
   values are typical for a car of this size, none was measured on this car. Stability control (ESC) is not included. */
(function (root) {
  'use strict';
  const PI = Math.PI, g = 9.81, clamp = (x, a, b) => x < a ? a : x > b ? b : x, near = (x, y, k) => x + (y - x) * Math.min(1, k);
  const C = {
    mass: 1200, sprung: 1062, base: 2.634, cgF: 1.106, cgR: 1.528, cgH: 0.54, tw: [0.747, 0.738], Iz: 1900, Ix: 430, Iy: 1650,
    mu: 0.85, kx: 14, ky: 11, Jw: 1.0, k: [20e3, 22e3], c: [1500, 1450], bar: 8e3, kt: 190e3, mw: 34,
    pedal: 3.6, foot: 300, boostGain: 4, boostA: 0.0316, master: 3.33e-4, front: 14.4e-5, rear: 5.2e-5, hand: 620,
    lock: 3 * PI, rack: 0.09, king: 0.647, arm: [-0.18, -0.057], inner: [-0.18, 0.294], rod: 0.296,
    psD: 7e-6, oilD: 9e-6, bump: 0.05, bumpL: 0.45,
  };
  const X = [C.cgF, C.cgF, -C.cgR, -C.cgR], Y = [C.tw[0], -C.tw[0], C.tw[1], -C.tw[1]];      // FL FR RL RR, left is +
  const N0 = i => C.mass * g / 2 * (i < 2 ? C.cgR : C.cgF) / C.base;

  function init(c, warm) {
    Object.assign(c, {
      steer: 0, sw: 0, dsw: 0, rack: 0, dl: [0, 0], psP: 0, hand: 0, bumpX: null,
      zb: 0, vb: 0, pit: 0, vpit: 0, rol: 0, vrol: 0, vy: 0, yaw: 0, psi: 0, X: 0, Y: 0, ay: 0,
      pb: c.amb.p - 60000, assist: 0, pMC: 0, pMCw: 0, absOn: false, absT: 0, hot: 0,
      oilFill: warm ? 0.6 : 0, oilQ: 0, oilBy: 0, pc: c.amb.p, blow: 0, pcvM: 0, pcvA: 0, can: 0.35, purge: 0, purgeF: 0,
      ac: false, acOn: false, pHi: 6e5, pLo: 6e5, Tev: c.amb.T, heat: 0.5, blower: 0, Tcab: c.amb.T + 4, lamps: 0, blink: 0, flash: 0, wip: 0, wipA: 0, wipR: 0, wipRA: 0,
      immo: 0, keyOn: 0, slowT: 0, shiftBad: 0,
    });
    c.wh = [0, 1, 2, 3].map(i => ({ w: 0, N: N0(i), Fx: 0, Fy: 0, sx: 0, p: 0, dp: 0, B: 0, T: c.amb.T, abs: 0, zw: 0, vz: 0, u: 0, road: 0 }));
  }

  /* Tyres, wheel speeds, differential and the movement of the car; every step of the engine calculation.
     Dt = torque on the crown wheel, Jc = inertia of engine-side parts seen by the wheels. */
  function drive(c, h, Dt, Jc, rw) {
    const v = c.v, W = c.wh; let Fx = 0, Fy = 0, Mz = 0, hold = 0;
    for (let i = 0; i < 4; i++) {
      const q = W[i], d = i < 2 ? c.dl[i] : 0, cd = d ? Math.cos(d) : 1, sd = d ? Math.sin(d) : 0;
      const ux = v - c.yaw * Y[i], uy = c.vy + c.yaw * X[i], vl = ux * cd + uy * sd, vs = uy * cd - ux * sd, wr = q.w * rw;
      const den = Math.max(Math.abs(vl), Math.abs(wr), 2.5), sx = (wr - vl) / den, sy = -vs / den, k = Math.hypot(C.kx * sx, C.ky * sy);
      const mu = C.mu * (1 - 0.15 * clamp((Math.hypot(sx, sy) - 0.2) / 0.8, 0, 1)), F = mu * q.N * (k > 1e-6 ? Math.tanh(k) / k : 1);
      const fl = F * C.kx * sx, fs = F * C.ky * sy, a = fl * cd - fs * sd, b = fl * sd + fs * cd;
      q.sx = sx; q.Fx = fl; q.Fy = fs; Fx += a; Fy += b; Mz += X[i] * b - Y[i] * a; hold += Math.min(q.B / rw, C.mu * q.N);
      q.R = fl * rw + q.B * Math.tanh(q.w / 0.6);
    }
    // the bevel gears of the differential share the torque equally and let the speeds differ
    const ac = (Dt - W[0].R - W[1].R) / (2 * C.Jw + Jc), df = (W[1].R - W[0].R) / (2 * C.Jw);
    W[0].w += (ac + df) * h; W[1].w += (ac - df) * h;
    W[2].w -= W[2].R / C.Jw * h; W[3].w -= W[3].R / C.Jw * h;
    const N = C.mass * g, down = N * Math.sin(Math.atan(c.amb.slope / 100));
    const acc = (Fx - 0.5 * 1.2 * 0.80 * v * Math.abs(v) - N * 0.0115 * Math.tanh(v / 0.08) - down) / C.mass;
    c.v += (acc + c.yaw * c.vy) * h; c.vy += (Fy / C.mass - c.yaw * v) * h; c.yaw += Mz / C.Iz * h;
    if (hold > 0 && Math.abs(c.v) < 0.15 && Math.abs(Dt / rw - down) < 0.95 * hold) { c.v = c.vy = c.yaw = 0; for (const q of W) q.w = 0; }   // brakes hold the standing car
    c.acc += ((c.v === 0 ? 0 : acc) - c.acc) * Math.min(1, h * 60); c.ay += (Fy / C.mass - c.ay) * Math.min(1, h * 60);
    c.ww = (W[0].w + W[1].w) / 2; c.Fx = W[0].Fx + W[1].Fx; c.slip = Math.abs(W[0].sx) > Math.abs(W[1].sx) ? W[0].sx : W[1].sx;
    c.x += c.v * h; c.psi += c.yaw * h;
    const cs = Math.cos(c.psi), sn = Math.sin(c.psi); c.X += (c.v * cs - c.vy * sn) * h; c.Y += (c.v * sn + c.vy * cs) * h;
  }

  /* Angle of one front wheel from the rack position: steering arm, track rod and rack end form a triangle. */
  function wheelAngle(s, shift, d) {
    const ax = C.arm[0], ay = s * C.arm[1], ix = C.inner[0], iy = s * C.inner[1] + shift - s * C.king;
    const f = q => Math.hypot(ax * Math.cos(q) - ay * Math.sin(q) - ix, ax * Math.sin(q) + ay * Math.cos(q) - iy) - C.rod;
    for (let k = 0; k < 4; k++) { const y = f(d), e = (f(d + 1e-4) - y) / 1e-4; d -= clamp(y / e, -0.2, 0.2); }
    return clamp(d, -0.8, 0.8);
  }

  function slow(c, H) {                              // everything slower than a millisecond
    const amb = c.amb, on = c.key > 0, W = c.wh, spd = Math.abs(c.v);
    // ---------------------------------------------------------------- brakes
    if (c.pm < c.pb - 1500) c.pb = near(c.pb, c.pm + 1500, H * 5);                // one-way valve: the intake sucks the servo empty
    const rod = c.brake * C.foot * C.pedal, as0 = c.assist, top = Math.max(0, C.boostA * (amb.p - c.pb));
    c.assist = near(as0, Math.min(C.boostGain * rod, top), H / 0.03);
    if (c.assist < as0) c.pb = Math.min(amb.p, c.pb + 9000 * (as0 - c.assist) / 2000);        // releasing the pedal uses up some vacuum
    c.pMC = near(c.pMC, Math.max(0, (rod + c.assist - 60) / C.master), H / 0.02);
    const lowR = Math.min(W[2].sx, W[3].sx); let act = false;
    for (let i = 0; i < 4; i++) {
      const q = W[i], lim = i < 2 ? c.pMC : Math.min(c.pMC, 30e5 + 0.3 * Math.max(0, c.pMC - 30e5)), s = i < 2 ? q.sx : lowR, p0 = q.p;
      if (on && spd > 1.4 && c.brake > 0.02 && s < -0.17) q.abs = 2;                         // about to lock: let fluid out
      else if (q.abs && (spd < 1.2 || c.brake < 0.02 || q.p > 0.97 * lim)) q.abs = 0;
      else if (q.abs === 2 && s > -0.12) q.abs = 1;                                         // hold
      else if (q.abs === 1 && s > -0.06) q.abs = 3;                                         // build up again
      q.p = q.abs === 2 ? q.p * Math.max(0, 1 - H * 28) : q.abs === 1 ? q.p : near(q.p, lim, H * (q.abs === 3 ? 7 : 1 / 0.03));
      q.dp = near(q.dp, (q.p - p0) / H, 0.2); if (q.abs) act = true;
      q.B = Math.max(0, q.p - 0.8e5) * (i < 2 ? C.front : C.rear) + (i > 1 ? c.hand * C.hand : 0);
      const P = Math.min(q.B, 2300) * Math.abs(q.w); q.B = Math.min(q.B, 2300);
      q.T += (P - (q.T - amb.T) * (6 + 1.6 * spd)) * H / (i < 2 ? 2400 : 2600);
    }
    if (act && !c.absOn && c.t - c.absT > 1) c.say('abs', 'ABS: kolo se začalo blokovat, jednotka pouští a vrací tlak');
    c.absOn = act; if (act) c.absT = c.t;

    // ---------------------------------------------------------------- steering
    const max = Math.min(C.lock, C.lock / 0.56 * Math.atan(C.base * 6 / Math.max(spd * spd, 1)));     // the driver does not turn more than the tyres can hold
    const pump = c.w > 40 ? 1 : 0, sw0 = c.sw, want = clamp(c.steer, -1, 1) * max, rate = pump ? 9 : 3;
    c.sw += clamp((want - c.sw) * H * 9, -rate * H, rate * H); c.dsw = near(c.dsw, (c.sw - sw0) / H, 0.05);
    c.rack = c.sw / C.lock * C.rack;
    for (let i = 0; i < 2; i++) c.dl[i] = Math.abs(c.rack) < 1e-5 ? 0 : wheelAngle(i ? -1 : 1, -c.rack, c.dl[i]);
    c.psP = near(c.psP, pump * (5 + 70 * Math.min(1, Math.abs(c.dsw) / 6) / (1 + spd / 7) + (Math.abs(c.sw) > 0.98 * C.lock ? 25 : 0)) * 1e5, H * 20);

    // ---------------------------------------------------------------- suspension: body on four springs, wheels on tyres
    const ax = c.acc + g * Math.sin(Math.atan(amb.slope / 100)), u = [], du = [];
    for (let i = 0; i < 4; i++) {
      const q = W[i], xw = c.x + (i < 2 ? 0 : -C.base); let r = 0;
      if (c.bumpX !== null) { const e = (xw - c.bumpX) / C.bumpL; if (e > 0 && e < 1) r = C.bump * Math.sin(PI * e) ** 2; }
      q.road = r; u[i] = q.zw - (c.zb + c.pit * X[i] + c.rol * Y[i]); du[i] = q.vz - (c.vb + c.vpit * X[i] + c.vrol * Y[i]); q.u = u[i];
    }
    if (c.bumpX !== null && c.x - C.base - 1 > c.bumpX) c.bumpX = null;
    let Fz = 0, Mp = 0, Mr = 0;
    for (let i = 0; i < 4; i++) {
      const q = W[i], a = i < 2 ? 0 : 1, over = Math.max(0, Math.abs(u[i]) - 0.07) * Math.sign(u[i]);     // rubber stops at the ends of the travel
      const F = C.k[a] * u[i] + C.c[a] * du[i] + 150e3 * over + (i < 2 ? C.bar * (u[i] - u[1 - i]) : 0), Ft = Math.max(C.kt * (q.road - q.zw), -N0(i));
      q.N = N0(i) + Ft; q.vz += (Ft - F) / C.mw * H; q.zw += q.vz * H; Fz += F; Mp += F * X[i]; Mr += F * Y[i];
    }
    c.vb += Fz / C.sprung * H; c.vpit += (Mp + C.sprung * ax * C.cgH) / C.Iy * H; c.vrol += (Mr + C.sprung * c.ay * C.cgH) / C.Ix * H;
    c.zb += c.vb * H; c.pit += c.vpit * H; c.rol += c.vrol * H;

    // ---------------------------------------------------------------- oil: the pump fills the channels, a valve limits the pressure.
    // KNOWN (workshop manual, 80 C): 0.8 bar at idle, 3.5 bar at 4000 rpm
    const visc = 1 + 9 * Math.exp(-(c.oil - 273) / 26), q = C.oilD * c.w / (2 * PI);          // m3/s
    c.oilFill = clamp(c.oilFill + (c.w > 3 ? q / 1.1e-4 * H : -H / 900), 0, 1);
    const free = (0.18 + c.rpm * 0.00083 * (visc / 1.41) ** 0.6) * 1e5, P = c.w > 1 ? c.oilFill ** 6 * Math.min(free, 4.6e5) : 0;
    c.oilP = near(c.oilP || 0, P / 1e5, H * 12); c.oilQ = q; c.oilBy = c.w > 1 ? clamp(1 - 4.6e5 / free, 0, 1) : 0;
    c.visc = visc;

    // ---------------------------------------------------------------- gas past the piston rings, its way back into the intake
    let b = 0; for (const y of c.cyl) b += 1.0e-7 * Math.max(0, y.p - c.pc) / Math.sqrt(287 * y.T) * 0.68;
    c.blow = near(c.blow, b, H * 5);
    const dm = Math.max(0, c.pc - c.pm), da = c.pc - amb.p + 250;
    c.pcvM = near(c.pcvM, Math.min(1.1e-6 * 0.68 * (dm > 45000 ? c.pc : Math.sqrt(dm * c.pc)) / 290, 1.2e-3), H * 10);
    c.pcvA = c.blow - c.pcvM;                         // + to the pipe before the throttle, - fresh air in
    c.pc = near(c.pc, amb.p - 400 + 2e6 * Math.max(0, c.pcvA), H * 10);

    // ---------------------------------------------------------------- fuel vapour from the tank waits in the canister, the engine burns it
    const may = c.running && c.closed && !c.hold && c.runT > 20 && c.cool > 333 && c.pedal > 0.03 && c.fuel === 'petrol';
    c.purge = near(c.purge, may ? 0.6 : 0, H * 2);
    c.purgeF = c.purge * c.can * 1.0e-4 * clamp((amb.p - c.pm) / 50000, 0, 1);              // kg/s of vapour
    c.can = clamp(c.can + 1.5e-5 * H - c.purgeF * H / 0.03, 0, 1);

    // ---------------------------------------------------------------- air conditioning and heating
    const full = c.pedal > 0.9, wantAC = c.ac && c.running && c.blower > 0 && !full && c.runT > 3 && c.rpm > 500;
    if (wantAC && (c.acOn ? c.Tev > 275.5 : c.Tev > 278.5)) c.acOn = true; else c.acOn = false;
    c.pHi = near(c.pHi, c.acOn ? (9 + 0.28 * (amb.T - 283) - (c.fan ? 1.5 : 0)) * 1e5 : 6e5, H * (c.acOn ? 0.5 : 0.12));
    c.pLo = near(c.pLo, c.acOn ? 2.6e5 : 6e5, H * (c.acOn ? 0.7 : 0.12));
    const air = c.blower * 0.028, mix = c.heat, Tin = c.blower ? amb.T + (c.ac ? (c.Tev - amb.T) * 0.85 : 0) : amb.T;
    c.Tev += ((c.acOn ? -3300 : 0) + (amb.T - c.Tev) * (12 + air * 1000)) * H / 2600;
    c.Tout = Tin + mix * 0.75 * (c.cool - Tin); c.Qheat = air * 1005 * (c.Tout - Tin);
    c.Tcab += ((c.Tout - c.Tcab) * air * 1005 + (amb.T + 3 - c.Tcab) * 45) * H / 26000;

    // ---------------------------------------------------------------- lights, indicators, wipers, immobiliser
    if (on) c.keyOn += H; else c.keyOn = 0;
    c.immo = !on ? 0 : c.keyOn < 0.12 ? 1 : 2;
    c.flash = c.blink && (on || c.blink === 3) ? (c.t * 1.5 % 1 < 0.5 ? 1 : 0) : 0;
    const move = (a, s, T) => { const k = s && on ? 2 * PI / (s === 2 ? 0.95 : 1.4) * T : 0; if (k) return (a + k * H) % (2 * PI); return a > 0.02 && on ? (a + 4.5 * H > 2 * PI ? 0 : a + 4.5 * H) : a > 0.02 ? a : 0; };     // finish the stroke, then park
    c.wipA = move(c.wipA, c.wip, 1); c.wipRA = move(c.wipRA, c.wipR, 0.8);
  }
  const lamp = { brake: c => c.brake > 0.02, reverse: c => c.key > 0 && c.gear < 0, low: c => c.lamps > 1, side: c => c.lamps > 0 };
  function amps(c) {                                  // current used by the car, key on
    return 20 + (c.fan ? 16 : 0) + (c.lamps ? 4 : 0) + (c.lamps > 1 ? 9.5 : 0) + (c.lamps > 2 ? 10 : 0) + (lamp.brake(c) ? 3.5 : 0) + (c.gear < 0 ? 1.8 : 0) + c.flash * (c.blink === 3 ? 7 : 3.6)
      + (c.wipA > 0.02 ? 6 : 0) + (c.wipRA > 0.02 ? 3 : 0) + [0, 3, 6, 11, 18][c.blower] + (c.acOn ? 3.5 : 0) + (c.absOn ? 15 : 0);
  }
  // torque the belt takes from the crankshaft, besides the alternator
  const belt = c => (c.w > 20 ? c.psP * C.psD / (2 * PI) + (c.acOn ? 0.62e-5 * (c.pHi - c.pLo) * 1.3 + 2 : 0) : 0);
  root.CarSys = { C, init, drive, slow, amps, belt, lamp, X, Y };
})(typeof module !== 'undefined' ? module.exports : window);
