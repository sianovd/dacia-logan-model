/* Simulation of one car: Dacia Logan MCV II, D4F 734 1.2 16V, JH3 gearbox. Runs in the browser and in Node.

   The engine is solved by crank angle (steps of at most 1 degree): gas in each cylinder has mass, temperature and
   composition; it flows through the valves, burns and pushes the piston. Torque, manifold pressure, revolutions and
   speed are results, they are not read from a table.

   MEASURED on the real car (drives of 2026-12-25 and 27): ignition map, throttle opening at full pedal, throttle
   flow, idle speed against coolant temperature, gear ratios 3-5, charging voltage, injection time.
   KNOWN from sources: bore, stroke, firing order, power, battery, tyre size.
   ESTIMATE: valve lift and timing, heat loss, friction, inertia, clutch, tyres, starter, cooling. */
(function (root) {
  'use strict';
  const S = root.CarSys || (typeof require !== 'undefined' ? require('./systems.js').CarSys : null);
  const PI = Math.PI, DEG = PI / 180, RG = 287, PREF = 101325;
  const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
  const lerp = (xs, ys, x) => {
    if (x <= xs[0]) return ys[0];
    for (let i = 1; i < xs.length; i++) if (x <= xs[i]) return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1]);
    return ys[ys.length - 1];
  };
  const G = {
    bore: 0.069, stroke: 0.0768, rod: 0.1226, chamber: 32.6e-6,
    offset: [0, 540, 180, 360],                     // firing TDC of cylinders 1-4, order 1-3-4-2
    intake: { peak: 472, dur: 272, lift: 0.0085, r: 0.0132, n: 2 },
    exhaust: { peak: 248, dur: 262, lift: 0.0080, r: 0.0112, n: 2 },
    gears: [0, 41 / 11, 43 / 21, 39 / 28, 35 / 34, 31 / 39], reverse: 3.545, final: 73 / 16,
    wheel: 1.93 / (2 * PI), mass: 1200,
  };
  const AP = PI * G.bore ** 2 / 4, CR = G.stroke / 2, VD = AP * G.stroke;
  const T = {                                      // tables measured on the car
    advRpm: [1000, 1500, 2000, 2500, 3000, 4500, 6000],
    advMap: [20, 40, 50, 60, 70, 80, 90, 97],
    adv: [[24, 24, 22, 20, 17, 13, 9, 7], [32, 32.6, 28.9, 27, 24, 20, 16, 11], [36.4, 35.3, 32.3, 30, 27.4, 24.4, 21.8, 14.8],
      [40.9, 38.6, 33.8, 31.5, 30, 28.1, 24.4, 17.6], [42.8, 39.4, 33.8, 31.1, 29.6, 28.5, 24.4, 19.1],
      [43, 40, 36, 34, 32, 30.5, 27, 23], [43, 40, 37, 35, 33, 32, 29, 26]],
    idleT: [7, 25, 40, 60, 85], idleN: [1020, 980, 905, 850, 745], idleThr: [15.2, 14.9, 14.5, 13.7, 12.9],
    // effective throttle area (mm2) against the throttle reading (%), from calibrate.js
    thr: [10.2, 12.9, 14.1, 15.3, 18.4, 19.6, 22, 24.7, 26.7, 28.2, 29.4, 31.4, 35.3, 45, 54, 80],
    area: [2, 7, 14, 20, 31, 38, 59, 75, 90, 106, 120, 146, 205, 420, 640, 1050],
  };
  function advance(rpm, map) {
    const i = T.advRpm.map((_, k) => lerp(T.advMap, T.adv[k], map));
    return lerp(T.advRpm, i, rpm);
  }
  const drop = a => { const s = CR * Math.sin(a); return CR + G.rod - CR * Math.cos(a) - Math.sqrt(G.rod ** 2 - s * s); };
  const dDrop = a => { const s = Math.sin(a), c = Math.cos(a); return CR * s + CR * CR * s * c / Math.sqrt(G.rod ** 2 - (CR * s) ** 2); };
  function lift(v, deg) {
    let x = (deg - v.peak + 1080) % 720 - 360;
    return Math.abs(x) < v.dur / 2 ? v.lift * Math.cos(PI * x / v.dur) ** 2 : 0;
  }
  const valveArea = (v, l) => v.n * 0.69 * Math.min(2 * PI * v.r * 0.94 * l, PI * v.r ** 2 * 0.80);
  const u = t => 690 * t + 0.08 * t * t, uInv = e => (-690 + Math.sqrt(690 * 690 + 0.32 * e)) / 0.16;
  const GAM = 1.36, CRIT = (2 / (GAM + 1)) ** (GAM / (GAM - 1)), CHOKE = Math.sqrt(GAM) * (2 / (GAM + 1)) ** ((GAM + 1) / (2 * (GAM - 1)));
  function orifice(A, pu, tu, pd) {                // mass flow, pu >= pd
    const r = pd / pu;
    let f;
    if (r <= CRIT) f = CHOKE;
    else if (r > 0.985) f = 0.1723 * (1 - r) / 0.015;
    else f = Math.sqrt(2 * GAM / (GAM - 1) * (r ** (2 / GAM) - r ** ((GAM + 1) / GAM)));
    return A * pu / Math.sqrt(RG * tu) * f;
  }

  class Car {
    constructor(o = {}) {
      const amb = this.amb = { p: 97600, T: 283, slope: 0 };
      this.pedal = 0; this.brake = 0; this.clutchPedal = 0; this.gear = 0; this.wantGear = 0; this.shift = 1; this.auto = true;
      this.key = 0; this.cranking = false; this.fuelType = 'petrol'; this.fuel = 'petrol';
      this.t = 0; this.th = (o.start ?? 95) * DEG; this.w = 0; this.thr = 12.9; this.idleI = 0;
      this.cool = o.warm === false ? 280 : 358; this.oil = this.cool; this.fan = 0; this.stat = 0; this.rad = 300;
      this.pm = amb.p; this.pe = amb.p; this.Te = 500; this.Tcat = o.warm === false ? 285 : 620; this.o2 = 0.5;
      this.soc = 0.92; this.V = 12.6; this.I = {}; this.railP = 0; this.sync = 0;
      this.lamS = 0.45; this.lamR = 0.7; this.trim = 0; this.lamE = 1; this.lamQ = [];
      this.v = 0; this.ww = 0; this.x = 0; this.acc = 0;
      this.hold = null; this.log = []; this.fuelUsed = 0; this.fuelRate = 0; this.torque = 0; this.tq = 0; this.airRate = 0;
      this.adv = 5; this.inj = 0; this.cut = false; this.running = false; this.heat = 0; this.pMax = 0;
      this.cyl = G.offset.map((off, i) => ({
        i, off, T: 300, air: 0, burnt: 0, fuel: 0, p: amb.p, V: 0, pp: amb.p, q: 0, pf: 0, sprayed: 0, target: 0, injT: 0, todo: 0,
        fired: false, sparked: false, x: 0, m0: 0, dur: 55, li: 0, le: 0, fi: 0, fe: 0, spark: -1, last: 0, trapped: 0, ve: 0, peak: 0, lastPeak: 0, dq: 0, lam: 1,
      }));
      S.init(this, o.warm !== false);
      for (const c of this.cyl) { c.V = this.vol(c); c.air = c.p * c.V / (RG * c.T); c.deg = this.local(c); }
    }
    local(c) { return ((this.th / DEG - c.off) % 720 + 720) % 720; }      // 0 = firing TDC, 180-360 exhaust, 360-540 intake
    vol(c) { return G.chamber + AP * drop(this.th - c.off * DEG); }
    get rpm() { return this.w * 30 / PI; }
    get map() { return this.pm / 1000; }
    get kmh() { return Math.abs(this.v) * 3.6; }
    say(k, s) { this.log.push({ t: this.t, k, s }); if (this.log.length > 60) this.log.shift(); }
    ratio() { return this.gear === 0 ? 0 : this.gear < 0 ? -G.reverse * G.final : G.gears[this.gear] * G.final; }
    start() { if (!this.running) { this.key = 1; this.cranking = true; this.crankT = 0; this.say('start', 'Startér zabral, baterie dodává velký proud'); } }
    stop() { this.key = 0; this.cranking = false; }
    setGear(g) {
      if (g < 0 && this.v > 0.7 || g > 0 && this.v < -0.7) { this.shiftBad = this.t; this.say('no', 'Nejdřív zastav: zpátečka nemá synchronizaci'); return; }
      if (g !== this.wantGear) { this.wantGear = g; this.shift = 0; }
    }

    step(dt) {                                      // advance by dt seconds
      let left = dt, n = 0;
      while (left > 1e-12 && n++ < 60000) {
        const h = Math.min(left, 0.0004, 1.0 * DEG / Math.max(this.w, 1));
        this.micro(h); left -= h;
      }
    }

    // filling the control unit expects: the last one of this cylinder, corrected for how the manifold pressure changed since
    veEst(c) { return clamp((c.ve || 0.62) + (c.vm ? 4.5e-6 * (this.pm - c.vm) : 0), 0.2, 1.05); }
    micro(h) {
      const amb = this.amb, rpm = this.rpm, on = this.key > 0;
      this.t += h;
      // ---------------------------------------------------------------- electrics
      const nA = rpm * 2.1, aMax = Math.max(0, 98 * (1 - Math.exp(-(nA - 900) / 1700)));
      let IS = 0, TS = 0;
      if (this.cranking && on) {
        const K = 0.42, R = 0.031;
        IS = Math.max(0, (this.V - K * this.w) / R); TS = 0.8 * K * IS;
        this.crankT += h;
        if (rpm > 520 && this.crankT > 0.3) { this.cranking = false; this.running = true; this.say('run', 'Motor chytil a běží sám, startér odpojen'); }
        if (this.crankT > 8) { this.cranking = false; }
      }
      const load = on ? S.amps(this) : 0.03 + (this.brake > 0.02 ? 3.5 : 0) + (this.blink === 3 ? this.flash * 7 : 0);
      const voc = 11.85 + 1.05 * this.soc, set = 14.35;
      this.surf = Math.max(0, (this.surf || 0) + (this.cranking ? h * 1.2 : -(this.surf || 0) * h / 50)); if (this.surf > 1) this.surf = 1;
      const need = load + (set - voc) / 0.3 + 26 * this.surf,        // after a start the battery takes back what the starter used
        IA = this.running && on ? Math.min(aMax, Math.max(need, 0)) : 0;
      const IB = IA - load - IS;                     // + charging
      const V = IB >= 0 ? Math.min(set, voc + 0.3 * IB) : voc + 0.0062 * IB;
      this.V += (V - this.V) * Math.min(1, h * 400);
      this.soc = clamp(this.soc + IB * h / (70 * 3600), 0, 1);
      this.I = { bat: IB, alt: IA, load, start: IS };
      const TA = this.w > 20 ? this.V * IA / 0.62 / this.w : 0;
      const pumpOn = on && (rpm > 60 || this.t - (this.keyT ?? -9) < 2);
      if (on && this.keyT === undefined) this.keyT = this.t;
      if (!on) this.keyT = undefined;
      this.pump = pumpOn && this.fuel === 'petrol';
      this.railP += ((pumpOn ? 3.5 : 0) - this.railP) * h * (pumpOn ? 6 : 0.02);

      // ---------------------------------------------------------------- control unit
      const clt = this.cool - 273;
      // first minute after a cold start: more speed and late spark heat the catalyst (seen in both drives)
      const heat = this.catHeat = this.running && clt < 60 ? clamp((55 - this.runT) / 15, 0, 1) : 0;
      const target = lerp(T.idleT, T.idleN, clt) + (this.fan ? 20 : 0) + (this.acOn ? 60 : 0) + 190 * heat;
      if (this.t >= (this.tick || 0)) { this.tick = this.t + 0.01; this.pedE = this.pedal; }      // the ECU reads the pedal every 10 ms (estimate)
      const pedal = this.auto && this.shift < 1 ? 0 : this.pedE;      // the driver lifts while changing gear
      this.idleN = target;
      const full = clamp(45.3 + 0.01 * (rpm - 2000), 38, 80);        // full pedal does not mean a fully open throttle
      const idleMode = pedal < 0.02;
      const eI = clamp((target - rpm) / 100, -2, 3);
      if (this.running && idleMode && target - rpm < 600 && rpm - target < 1500) this.idleI = clamp(this.idleI + eI * h * 0.12, -4, 3);
      const base = lerp(T.idleT, T.idleThr, clt) + 1.4 * heat + this.idleI + (idleMode ? eI * 0.12 + 1.6 * clamp((target - rpm - 45) / 100, 0, 3) + lerp([100, 500, 1300, 2300], [0, 0.8, 1.3, 2.4], rpm - target) : 0);
      if (this.running) this.runT = (this.runT || 0) + h; else this.runT = 0;
      let want = this.cranking ? 17 : base + (full - base) * clamp(pedal, 0, 1) ** 1.35;
      if (!on) want = 11.5;
      this.thrWant = want;
      this.thr += clamp((want - this.thr) * Math.min(1, h / 0.045), -h * 700, h * 700);
      const limit = rpm > 6200;
      const cutWas = this.cut;
      this.cut = !on || limit || (this.runT > 2 && idleMode && rpm > target + (cutWas ? 550 : 900));
      if (this.cut && !cutWas && on && !limit) this.say('cut', 'Plyn puštěný v otáčkách: vstřik vypnutý, auto brzdí motorem');
      if (this.running && rpm < 250) { this.running = false; this.say('stall', 'Motor zhasl'); }
      const mapK = this.map;
      const mapAdv = advance(rpm, mapK);
      if (idleMode) {                                 // at idle the spark reacts faster than the throttle and keeps the speed
        this.rf = (this.rf ?? rpm) + (rpm - (this.rf ?? rpm)) * Math.min(1, h / 0.25);
        const a = 3 - 5.6 * heat, b = clamp(a + (target - rpm) * 0.05 - (rpm - this.rf) * 0.12, a - 9, a + 16), k = this.runT > 2 ? clamp((rpm - target - 250) / 400, 0, 1) : 0;
        this.adv = b + (mapAdv - b) * k;
      } else { this.adv = mapAdv + (this.fuel === 'lpg' ? 3 : 0); this.rf = rpm; }
      this.adv -= this.kret || 0;
      if (this.cranking) this.adv = 6;
      if (this.hold && this.hold.adv !== undefined) this.adv = this.hold.adv;
      const rich = pedal > 0.85 && mapK > 85 ? 0.89 : 1;
      this.closed = rich === 1 && this.running && !this.cut && clt > 15;
      const cold = this.cranking ? 1 + 1.2 * clamp((60 - clt) / 60, 0, 1) + 0.25 : 1 + 0.10 * clamp((45 - clt) / 45, 0, 1);
      if (this.closed) this.trim = clamp(this.trim + (this.lamS > 0.45 ? -1 : 1) * h * (0.03 + 0.1 * clamp(rpm / 3000, 0, 1)), -0.2, 0.2);
      else this.trim += (0 - this.trim) * Math.min(1, h * 3);
      if (this.fuelType === 'lpg' && this.fuel !== 'lpg' && this.running && clt > 40 && rpm > 1000) { this.fuel = 'lpg'; this.say('lpg', 'Přepnuto na LPG: benzínové vstřiky stojí, plynové pracují'); }
      if (this.fuelType === 'petrol' && this.fuel !== 'petrol') { this.fuel = 'petrol'; this.say('pet', 'Přepnuto na benzín'); }
      const lpg = this.fuel === 'lpg', AFR = lpg ? 15.6 : 14.6, LHV = lpg ? 46e6 : 43.2e6;

      // ---------------------------------------------------------------- crank rotation and cylinders
      const dth = this.w * h, Up = 2 * G.stroke * this.w / (2 * PI), Tman = amb.T + 12 + (this.cool - amb.T) * 0.10;
      let Mg = 0, dmMan = 0, dmExh = 0, heExh = 0, wall = 0;
      this.th += dth;
      for (const c of this.cyl) {
        const was = c.deg, deg = c.deg = this.local(c), a = deg * DEG, V = G.chamber + AP * drop(a), dV = V - c.V;
        const li = c.li = lift(G.intake, deg), le = c.le = lift(G.exhaust, deg);
        const pass = d => was <= d ? deg > d && deg - was < 90 : deg > d && deg < was - 600;
        let m = c.air + c.burnt + c.fuel, E = m * u(c.T) - c.p * dV;
        // runner: a column of air with inertia feeding a small port volume in front of the valve
        c.q += ((this.pm - c.pp) * 6.6e-4 / 0.42 - c.q * Math.abs(c.q) * 4300 - c.q * 30) * h;
        let fi = 0, fe = 0;
        if (li > 1e-5) {
          const A = valveArea(G.intake, li);
          fi = c.pp > c.p ? orifice(A, c.pp, Tman, c.p) : -orifice(A, c.p, c.T, c.pp) * 0.8;
          // never move more gas in one step than would level both pressures, otherwise the solution chatters
          const eq = 0.6 * Math.abs(c.pp - c.p) / (1.35 * RG * (c.T / V + Tman / 1.9e-4)) / h;
          fi = clamp(fi, -eq, eq);
          let d = fi * h;
          if (d >= 0) {
            const k = Math.min(1, d / (c.pp * 1.9e-4 / (RG * Tman)));
            const fu = c.pf * k; c.pf -= fu;
            // exhaust gas pushed back into the port returns first
            const b = Math.min(d, c.back || 0); c.back = (c.back || 0) - b;
            const gas = lpg ? fu * 0.6 : 0;           // LPG arrives as gas and takes the place of some air
            c.air += Math.max(d - b - gas, 0); c.burnt += b; c.fuel += fu;
            E += d * (u(Tman + (b ? 250 : 0)) + RG * Tman) - (lpg ? 0 : fu * 330e3 * 0.55);
          } else {
            const f = -d / m; c.back = (c.back || 0) + c.burnt * f; c.pf += c.fuel * f;
            c.air *= 1 - f; c.burnt *= 1 - f; c.fuel *= 1 - f; E += d * (u(c.T) + RG * c.T);
          }
        }
        c.pp = Math.max(8000, c.pp + (c.q - fi) * h * 1.3 * RG * Tman / 1.9e-4);
        dmMan -= c.q * h;
        if (le > 1e-5) {
          const A = valveArea(G.exhaust, le);
          fe = c.p > this.pe ? orifice(A, c.p, c.T, this.pe) : -orifice(A, this.pe, this.Te, c.p) * 0.8;
          const eq = 0.6 * Math.abs(c.p - this.pe) / (1.35 * RG * (c.T / V + this.Te / 2.2e-3)) / h;
          fe = clamp(fe, -eq, eq);
          const d = fe * h;
          if (d >= 0) {
            const f = Math.min(0.5, d / m); c.air *= 1 - f; c.burnt *= 1 - f; c.fuel *= 1 - f;
            E -= f * m * (u(c.T) + RG * c.T); dmExh += f * m; heExh += f * m * c.T;
          } else { c.burnt -= d; E -= d * (u(this.Te) + RG * this.Te); dmExh += d; heExh += d * this.Te; }
        }
        c.fi = fi; c.fe = fe;
        // injection: computed while the previous exhaust stroke runs, sprayed onto the closed intake valve
        if (pass(200)) {
          c.target = 0; c.sprayed = 0;
          if (this.sync > 1.2 && !this.cut && on && this.immo === 2 && (lpg || this.railP > 1.5)) {
            const ve = this.veEst(c), air = ve * VD * this.pm / (RG * Tman);
            c.target = air / AFR / rich * cold * (1 + this.trim);
          }
          c.todo = c.target;
        }
        if (c.target > 0 && deg > 200 && deg < 560) {      // pedal pressed after the main dose was computed: add an extra one
          const need = this.veEst(c) * VD * this.pm / (RG * Tman) / AFR / rich * cold * (1 + this.trim);
          if (need > c.target * 1.08) { c.todo += need - c.target; c.target = need; this.extra = this.t; }
        }
        if (c.target) this.inj = c.target * 1e6 / 2.45 + 0.9;      // ms including 0.9 ms before the needle lifts
        else if (this.cut) this.inj = 0;
        c.injT = c.todo > 0 ? 1 : 0;
        if (c.injT) { const k = Math.min(c.todo, 2.45e-3 * h); c.todo -= k; c.pf += k; c.sprayed += k; this.fuelUsed += k; }
        // intake valve closed: what is trapped decides the work of this cycle
        if (pass(604)) {
          c.trapped = c.air; c.ve = clamp(c.air * RG * Tman / (VD * this.pm), 0.2, 1.3); c.vm = this.pm; c.lam = c.fuel > 1e-8 ? c.air / c.fuel / AFR : 9;
          c.res = c.burnt / (c.air + c.burnt); c.sparked = false; c.fired = false; this.airCycle = c.air;
        }
        if (pass(180)) { c.lastPeak = c.peak; c.peak = 0; this.lamQ.push({ t: this.t + 0.05 + 4 / Math.max(rpm, 200) * 60 / 4, l: c.fired ? c.lam : 9 }); }
        // spark and burning
        const sp = 720 - this.adv;
        if (!c.sparked && deg > 604 && deg >= sp || (!c.sparked && deg < 40 && c.trapped > 0)) {
          c.sparked = true; c.spark = this.t;
          if (on && this.sync > 1 && c.lam > 0.55 && c.lam < 1.55 && c.res < 0.45) {
            c.fired = true; c.x = 0; c.a0 = deg; c.f0 = c.fuel; c.air0 = c.air; c.b0 = c.burnt;
            c.dur = (46 + 9 * Math.sqrt(rpm / 2500) + 75 * Math.max(0, c.res - 0.06) + 60 * Math.max(0, c.lam - 1.05)) * (lpg ? 1.04 : 1) * (this.cranking ? 0.8 : 1) * (1 + 0.35 * clamp((345 - this.cool) / 60, 0, 1));
          }
        }
        // knock: would the last unburnt gas ignite by itself before the flame arrives? (Douaud and Eyzat, sum over the cycle)
        // scaled (1.68) so that the spark timing measured on the car stays just below knock on a mild day and touches it in a hot one
        if (deg > 604 && was <= 604) { c.kn = 0; c.kT = c.T; c.kp = c.p; }
        else if (c.kT && (deg > 660 || deg < 60) && c.x < 0.95) {
          const pa = c.p / 101325, Tu = c.kT * (c.p / c.kp) ** 0.255;
          c.kn += h / (1.68 * 0.01768 * (lpg ? 1.12 : 0.95) ** 3.402 * pa ** -1.7 * Math.exp(3800 / Tu));
        } else if (deg > 60 && deg < 90 && c.kT) {
          c.knock = c.kn; c.kT = 0;
          if (c.kn > 1 && this.running && !this.noKnock) { this.kret = Math.min(6, (this.kret || 0) + 1.5); this.knockT = this.t; }     // the sensor hears it, the ECU retards the spark
        }
        c.dq = 0;
        if (c.fired && c.x < 1) {
          const y = ((deg - c.a0 + 720) % 720) / c.dur, x = y >= 1 ? 1 : 1 - Math.exp(-5.2 * y ** 2.9), dx = Math.max(0, x - c.x);
          const use = Math.min(c.f0, c.air0 / AFR);
          c.dq = use * dx * LHV * 0.93 * (1 - 0.12 * clamp((345 - this.cool) / 60, 0, 1)); E += c.dq; c.x = x;
          const ox = Math.min(c.air, use * AFR * dx), fu = Math.min(c.fuel, c.f0 * dx);
          c.air -= ox; c.fuel -= fu; c.burnt += ox + fu;
        }
        // heat to the walls (Woschni)
        const pk = c.p / 1000, ws = 2.28 * Up + 0.5 + (c.fired && c.x > 0 && deg < 180 ? 3.24e-3 * 0.6 * 350 * Math.min(1, pk / 2500) * 6 : 0);
        const hc = 3.26 * G.bore ** -0.2 * pk ** 0.8 * c.T ** -0.55 * ws ** 0.8;
        const Q = hc * (2 * AP + PI * G.bore * (V - G.chamber) / AP + 0.002) * (c.T - (this.cool + 60)) * h * 1.15;
        E -= Q; wall += Q;
        m = c.air + c.burnt + c.fuel;
        c.T = clamp(uInv(E / m), 200, 3400); c.V = V; c.p = m * RG * c.T / V;
        if (c.p > c.peak) c.peak = c.p;
        c.M = (c.p - amb.p) * AP * dDrop(a); Mg += c.M;
      }
      this.kret = Math.max(0, (this.kret || 0) - h * 0.4);
      if (this.purgeF > 1e-9) for (const c of this.cyl) c.pf += this.purgeF * h / 4;
      // ---------------------------------------------------------------- intake plenum and exhaust
      const Ath = lerp(T.thr, T.area, this.thr) * 1e-6;
      const fT = this.pm < amb.p ? orifice(Ath, amb.p, amb.T, this.pm) : -orifice(Ath, this.pm, Tman, amb.p);
      this.fThr = fT;
      if (this.hold && this.hold.map) this.pm = this.hold.map * 1000;
      else this.pm = Math.max(9000, this.pm + (fT * h + dmMan) * 1.25 * RG * Tman / 2.6e-3);
      this.airRate += (fT - this.airRate) * Math.min(1, h * 12);
      const mE = this.pe * 2.2e-3 / (RG * this.Te);
      const out = this.pe > amb.p ? orifice(6.2e-4, this.pe, this.Te, amb.p) : -orifice(6.2e-4, amb.p, 500, this.pe);
      this.fExh = out;
      let tE = (mE * this.Te + heExh) / Math.max(mE + dmExh, 1e-6);
      tE -= (tE - 380) * h * (0.9 + 25 * Math.abs(out));
      this.pe = clamp((mE + dmExh - out * h) * RG * tE / 2.2e-3, 60000, 300000); this.Te = clamp(tE, 285, 1400);
      const o = Math.max(out, 0);
      // the pipe to the underfloor catalyst cools the gas (gas-side film in series with the hot outer surface, 9 W/K);
      // the reaction needs oxygen, so a rich mixture at full load gives little heat
      const Tin = amb.T + (this.Te - amb.T) * Math.exp(-1 / (1.25 + o * 1100 / 9)), burn = clamp(1 - (0.99 - this.lamE) * 10, 0.15, 1);
      this.Tcat += (o * 1100 * (Tin - this.Tcat) + (this.running && !this.cut && this.Tcat > 480 ? o * 130e3 * burn : 0) - (this.Tcat - amb.T) * 1.9) * h / 1500;

      // oxygen sensors: gas reaches them late, the catalyst stores oxygen
      while (this.lamQ.length && this.lamQ[0].t < this.t) this.lamE = this.lamQ.shift().l;
      const sLam = this.lamE < 1 ? 0.86 : 0.08;
      this.lamS += (sLam - this.lamS) * Math.min(1, h * 22);
      if (this.running) this.o2 = clamp(this.o2 + (Math.min(this.lamE, 3) - 1) * o * h * 220, 0, 1);
      this.lamR += ((this.o2 > 0.97 ? 0.05 : 0.74 - 0.05 * this.o2) - this.lamR) * Math.min(1, h * 4);

      // ---------------------------------------------------------------- torque, clutch, gearbox, wheels, car
      const pk = Math.max(...this.cyl.map(c => c.lastPeak)) / 1e5;
      const visc = 1 + 5 * Math.exp(-(this.oil - 263) / 30);
      const fmep = ((0.27 + 0.0045 * pk + 0.062 * Up) * visc + 0.0016 * Up * Up + 0.10) * 1e5;
      const TF = fmep * 4 * VD / (4 * PI) * Math.tanh(this.w / 1.5);
      const TB = this.TB = this.hold ? 0 : S.belt(this);
      const Me = Mg - TF - TA - TB + TS;
      this.Mnow = Mg - TF - TA - TB;
      this.tq += ((this.w < 3 ? 0 : this.Mnow) - this.tq) * Math.min(1, h * Math.max(this.w, 5) / 12);
      if (this.hold && this.hold.rpm) { this.w = this.hold.rpm * PI / 30; }
      else {
        if (this.shift < 1) {
          this.shift = Math.min(1, this.shift + h / 0.55);
          if (this.shift > 0.35 && this.gear !== this.wantGear) { this.gear = this.wantGear; this.say('gear', this.gear ? `Zařazeno: ${this.gear < 0 ? 'zpátečka' : this.gear + '. stupeň'}` : 'Neutrál'); }
        }
        const r = this.ratio();
        let grip = this.shift < 1 ? clamp((this.shift - 0.5) / 0.5, 0, 1) : 1;
        const wi = this.ww * r;                      // clutch disc speed
        if (this.auto) { const sl = Math.abs(wi) < this.w - 3 || wi < 85 ? clamp((rpm - 830 - 250 * (1 - this.pedal)) / 1000, 0, 1) : 1; grip *= wi * 30 / PI > 1000 ? 1 : Math.min(1, sl * 0.9); }
        grip *= 1 - clamp((this.clutchPedal - 0.25) / 0.5, 0, 1);
        this.grip = r ? grip : 0; this.wi = wi;
        const cap = 175 * this.grip, TC = r ? clamp(160 * (this.w - wi), -cap, cap) : 0;
        this.TC = TC;
        this.w += (Me - TC) * h / 0.115;
        if (this.w < 0) this.w = 0;
        if (this.w > 1 && !this.cranking && !this.running && this.key && rpm > 420) this.running = true;
        // four wheels against the road, differential, brakes: systems.js
        const Dt = TC * r * (TC * this.ww * r >= 0 ? 0.93 : 1 / 0.93);
        S.drive(this, h, Dt, r ? 0.012 * r * r : 0, G.wheel);
      }
      if (this.w > 5) this.sync = Math.min(2, this.sync + dth / (2 * PI)); else this.sync = 0;
      if (this.auto && this.autoShift && this.shift === 1 && this.gear > 0) this.shiftLogic(rpm);
      this.pMax = pk;
      this.follow(h);

      // ---------------------------------------------------------------- heat
      const Qw = wall / h * 0.75 + TF * this.w * 0.6;
      this.stat = clamp((this.cool - 273 - 83) / 6, 0, 1);
      if (this.cool - 273 > 97) this.fan = 1; else if (this.cool - 273 < 92) this.fan = this.acOn && this.v < 11 ? 1 : 0;
      const air = 40 + 95 * Math.sqrt(Math.max(this.v, 0)) + this.fan * 420, Qr = this.stat * air * (this.cool - amb.T) * 1.6;
      this.cool += (Qw - Qr - (this.cool - amb.T) * 14 - (this.Qheat || 0)) * h / 72e3;
      this.rad += (Qr / (air * 1.6 + 1) + amb.T - this.rad) * h * 0.2;
      this.oil += (this.cool + 6 + rpm * 0.002 - this.oil) * h / 160;
      this.slowT += h; if (this.slowT >= 0.001) { S.slow(this, this.slowT); this.slowT = 0; }
    }
    /* What follows a quick pedal movement, in the order it really happens; times are results of the calculation. */
    follow(h) {
      const c = this.chain, p = this.pedal, map = this.map;
      this.pSlow = (this.pSlow ?? p) + (p - (this.pSlow ?? p)) * Math.min(1, h / 0.12);
      if (this.running && Math.abs(p - this.pSlow) > 0.2 && (!c || c.up !== p > this.pSlow || this.t - c.t0 > 1.5)) {
        const up = p > this.pSlow;
        this.pSlow = p;
        this.chain = { t0: this.t, up, map0: map, thr0: this.thr, tq0: this.tq, rpm0: this.rpm, v0: this.v, air0: Math.max(...this.cyl.map(q => q.trapped)), done: {}, items: [] };
        this.chain.items.push({ id: 'pedal', ms: 0, v: p });
        return;
      }
      if (!c || this.t - c.t0 > 3) return;
      const hit = (id, ok, v) => { if (ok && !c.done[id]) { c.done[id] = 1; c.items.push({ id, ms: (this.t - c.t0) * 1000, v }); } };
      if (c.up) {
        if (this.shift < 1 && c.items.length === 1) c.wait = 1;          // the automatic clutch is still busy with a gear
        if (c.wait && this.shift >= 1) hit('shift', true, this.gear);
        hit('move', this.thr > c.thr0 + 1, this.thr);
        hit('open', this.thr > c.thr0 + 0.9 * (this.thrWant - c.thr0) && this.thrWant > c.thr0 + 3, this.thr);
        hit('map', map > c.map0 + 0.8 * (this.amb.p / 1000 - c.map0) && this.amb.p / 1000 - c.map0 > 8, map);
        hit('dose', this.extra > c.t0, this.inj);
        const q = this.cyl.find(q => q.fired && q.spark > c.t0 && q.trapped > c.air0 * 1.25);
        hit('fire', !!q, q ? { cyl: q.i + 1, air: q.trapped / c.air0 } : 0);
        hit('torque', c.done.fire && this.tq > Math.max(c.tq0 + 25, 50), this.tq);
        hit('wheels', this.gear && this.Fx > 600 && this.tq > c.tq0 + 20, this.Fx);
        hit('speed', this.gear ? this.v > c.v0 + 0.278 : this.rpm > c.rpm0 * 1.5, this.gear ? this.kmh : this.rpm);
      } else {
        hit('close', this.thrWant < c.thr0 - 3 && this.thr < this.thrWant + 1.5, this.thr);
        hit('cut', this.cut, this.rpm);
        hit('vacuum', map < c.map0 - 0.7 * (c.map0 - 24) && c.map0 > 35, map);
        hit('brake', this.tq < -5, this.tq);
      }
    }
    shiftLogic(rpm) {
      const up = 1900 + 3600 * this.pedal ** 1.6, dn = 1150 + 1500 * this.pedal ** 2;
      if (this.t - (this.lastS || 0) < 1.2) return;
      if (rpm > up && this.gear < 5 && this.grip > 0.9) { this.setGear(this.gear + 1); this.lastS = this.t; }
      else if (rpm < dn && this.gear > 1) { this.setGear(this.gear - 1); this.lastS = this.t; }
    }
  }
  root.CarSim = { Car, G, T, lift, drop, advance, lerp, VD };
})(typeof module !== 'undefined' ? module.exports : window);
