/* Whole-car check: cold start, warm idle, full throttle, 0-100 km/h, cruising, overrun, LPG.  node simulation/scenario.js [name] */
const { CarSim } = require('./engine.js');
const f = (c) => `t ${c.t.toFixed(2)} rpm ${c.rpm.toFixed(0)} map ${c.map.toFixed(0)} thr ${c.thr.toFixed(1)} v ${c.kmh.toFixed(0)} g${c.gear} M ${c.tq.toFixed(0)} V ${c.V.toFixed(2)} Ib ${c.I.bat?.toFixed(0)} inj ${c.inj.toFixed(1)} adv ${c.adv.toFixed(1)} clt ${(c.cool - 273).toFixed(0)} trim ${(c.trim * 100).toFixed(1)} res ${(c.cyl[0].res * 100 || 0).toFixed(0)}% cat ${(c.Tcat - 273).toFixed(0)}`;
const run = (c, s, n = 1, fn) => { for (let i = 0; i < n; i++) { for (let k = 0; k < 20; k++) { fn && fn(c); c.step(s / n / 20); } console.log(f(c)); } };
const warm = () => { const c = new CarSim.Car(); c.start(); while (c.t < 3) c.step(0.02); return c; };
const S = {
  cold() { const c = new CarSim.Car({ warm: false }); c.key = 1; run(c, 1); c.start(); run(c, 2, 8); run(c, 24, 8); },
  idle() { const c = new CarSim.Car(); c.start(); run(c, 1, 5); run(c, 12, 12); c.pedal = 1; run(c, 1, 3); c.pedal = 0; run(c, 9, 12); },
  accel() { const c = warm(); c.autoShift = true; c.setGear(1); run(c, 1); c.pedal = 1; let t0 = c.t, d = 0; while (c.kmh < 100 && c.t < t0 + 40) { c.step(0.02); if (c.t - t0 > d) { d += 1; console.log(f(c)); } } console.log('0-100 km/h', (c.t - t0).toFixed(1), 's'); },
  cruise() {
    const c = warm(); c.gear = c.wantGear = 5; c.v = 25; c.ww = c.v / CarSim.G.wheel; c.w = c.ww * c.ratio(); c.pedal = 0.3; let I = 0.3;
    const cc = c => { I += (90 - c.kmh) * 0.0004; c.pedal = Math.min(1, Math.max(0.03, I + (90 - c.kmh) * 0.05)); }; run(c, 15, 5, cc); const u = c.fuelUsed, x = c.x; run(c, 5, 1, cc);
    console.log('90 km/h:', ((c.fuelUsed - u) / 0.745 / (c.x - x) * 1e5).toFixed(2), 'l/100 km'); c.pedal = 0; run(c, 4, 4); c.brake = 1; run(c, 5, 5);
  },
  lpg() { const c = warm(); c.fuelType = 'lpg'; c.pedal = 0.2; run(c, 2, 4); c.pedal = 0; run(c, 6, 4); },
};
for (const k of process.argv[2] ? [process.argv[2]] : Object.keys(S)) { console.log('== ' + k); const t = Date.now(); S[k](); console.log('computed in', Date.now() - t, 'ms'); }
