/* Checks engine.js against the catalogue and against drives recorded on the car.
   node simulation/calibrate.js full | area drive.json | test drive.json   (three parts, can run at once; the recording is private and stays out of the repository) */
const { CarSim } = require('./engine.js'), fs = require('fs');
const { Car, T, lerp } = CarSim;
function hold(rpm, o = {}) {
  const c = new Car(); c.key = 1; c.running = true; c.sync = 2; c.hold = { rpm, map: o.map, adv: o.adv }; c.pedal = o.pedal ?? 1; if (o.clt) c.cool = c.oil = o.clt + 273; c.railP = 3.5; c.soc = 0.9;
  c.w = rpm * Math.PI / 30; c.amb.p = o.p ?? 101300; c.amb.T = o.T ?? 293; if (o.lpg) { c.fuelType = c.fuel = 'lpg'; }
  const cyc = 120 / rpm; c.step(cyc * 14);
  let w = 0, f0 = c.fuelUsed, n = 0, air = 0, pk = 0; const h = cyc / 720;
  for (let i = 0; i < 720 * 4; i++) { c.micro(h); w += c.Mnow; n++; air += c.fThr; pk = Math.max(pk, c.pMax); }
  const trapped = c.cyl.reduce((a, q) => a + q.trapped, 0);
  return { rpm, M: w / n, kW: w / n * rpm * Math.PI / 30000, map: c.map, ve: trapped / (4 * CarSim.VD * c.amb.p / (287 * c.amb.T)), mdot: trapped / cyc, pk, res: c.cyl[0].res, adv: c.adv, Te: c.Te - 273, pe: c.pe / 1e5, inj: c.inj, bsfc: (c.fuelUsed - f0) / (4 * cyc) * 3.6e6 / (w / n * rpm * Math.PI / 30000), lam: c.cyl[0].lam };
}
module.exports = { hold };
if (require.main === module) {
  const part = process.argv[2] || 'full';
  if (part === 'full') {
  console.log('FULL LOAD (catalogue 107 Nm at 4250, 55 kW at 5500)');
  for (const r of [1000, 1500, 2000, 2500, 3000, 3500, 4250, 5000, 5500, 6000]) {
    const o = hold(r); console.log(Object.entries(o).map(([k, v]) => k + ' ' + (+v).toFixed(k === 'mdot' ? 4 : 2)).join('  '));
  }
  const l = hold(5500, { lpg: true }); console.log('LPG 5500: ' + l.kW.toFixed(1) + ' kW (registration 53)');
  }
  if (part === 'idle') {                                              // measured idle points: torque must come out near zero
    for (const o of [[745, 31, 3, 85], [900, 42, 2.3, 41], [975, 38, 3.4, 37], [1181, 44, -2.6, 27]]) {
      const r = hold(o[0], { map: o[1], adv: o[2], clt: o[3], p: 97600, T: 283, pedal: 0.5 });
      console.log(`${o[0]} rpm ${o[1]} kPa ${o[3]} C: torque ${r.M.toFixed(1)} Nm, air ${(r.mdot * 3600).toFixed(1)} kg/h, injection ${r.inj.toFixed(1)} ms, residual ${(r.res * 100).toFixed(0)} %`);
    }
  }
  if (process.argv[3]) {
    const d = JSON.parse(fs.readFileSync(process.argv[3])).filter(o => o.dmap <= 4 && o.drpm < 90 && o.v > 8 && o.map < 93);
    if (part === 'area') {
    const bins = {};
    for (const o of d.filter((_, i) => i % 6 === 0)) {             // half of the points sets the throttle, the other half tests it
      const s = hold(o.rpm, { map: o.map, p: 97600, T: 283, pedal: 0.5 });
      const r = o.map / 97.6, g = 1.36, cr = (2 / (g + 1)) ** (g / (g - 1));
      const f = r <= cr ? 0.676 : r > .985 ? .1723 * (1 - r) / .015 : Math.sqrt(2 * g / (g - 1) * (r ** (2 / g) - r ** ((g + 1) / g)));
      const A = s.mdot / (97600 / Math.sqrt(287 * 283) * f) * 1e6;
      (bins[Math.round(o.thr / 2) * 2] ||= []).push([o.thr, A]);
    }
    console.log('THROTTLE AREA', Object.entries(bins).map(([k, v]) => { v.sort((a, b) => a[1] - b[1]); const m = v[v.length >> 1]; return `${m[0].toFixed(1)}:${m[1].toFixed(0)}(${v.length})`; }).join(' '));
    }
    if (part === 'test') {
    let e = [];
    for (const o of d.filter((_, i) => i % 8 === 1)) {
      const c = new Car(); c.key = 1; c.running = true; c.sync = 2; c.railP = 3.5; c.hold = { rpm: o.rpm }; c.w = o.rpm * Math.PI / 30; c.amb.p = 97600; c.pedal = 0.5;
      Object.defineProperty(c, 'thr', { get: () => o.thr, set() { } }); c.pm = o.map * 1000;
      c.step(0.8); let s = 0; for (let i = 0; i < 200; i++) { c.step(0.001); s += c.map; } e.push(s / 200 - o.map);
    }
    const ab = e.map(Math.abs).sort((a, b) => a - b);
    console.log(`MANIFOLD PRESSURE, points not used for setting: ${e.length}, mean error ${(e.reduce((a, b) => a + b) / e.length).toFixed(1)} kPa, median |error| ${ab[ab.length >> 1].toFixed(1)}, 90 % within ${ab[Math.floor(ab.length * .9)].toFixed(1)} kPa`);
    }
  }
}
