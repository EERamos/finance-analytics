"use strict";
/* Validación web ola 3 sin navegador: stub DOM/canvas, ejecuta todos los
   docs/*.js y comprueba cifras renderizadas == outputs/*.json y que el
   DCF/payoff en JS coincide con la rejilla/referencia de Python.
   Uso: node tests/validate_wave3.js  (exit != 0 si algo falla) */
const fs = require("fs"), path = require("path"), vm = require("vm");
const ROOT = path.join(__dirname, "..");
let failures = 0;
const check = (name, cond) => {
  console.log((cond ? "OK   " : "FAIL ") + name);
  if (!cond) failures++;
};

function makeEl(id) {
  const el = {
    id, children: [], style: {}, dataset: {}, hidden: false,
    textContent: "", innerHTML: "", checked: true, value: "2",
    clientWidth: 900, clientHeight: 400, width: 0, height: 0,
    classList: { add() {}, remove() {} },
    setAttribute() {}, getAttribute() { return null; },
    addEventListener(ev, fn) { (el._ev = el._ev || {})[ev] = fn; },
    appendChild(c) { el.children.push(c); return c; },
    querySelector() { return makeEl(id + ">q"); },
    querySelectorAll() { return el.children; },
    getBoundingClientRect() { return { left: 0, top: 0, width: 900, height: 400 }; },
    getContext() {
      return new Proxy({}, { get: (t, k) =>
        k === "measureText" ? () => ({ width: 10 }) : (() => {}),
        set: () => true });
    },
  };
  return el;
}
const els = {};
const sandbox = {
  console, Math, JSON, Date, Number, String, Array, Object,
  devicePixelRatio: 1,
  document: {
    getElementById: id => (els[id] = els[id] || makeEl(id)),
    createElement: tag => makeEl(tag),
    querySelector: () => makeEl("q"), querySelectorAll: () => [],
  },
  addEventListener() {},
};
sandbox.window = sandbox;
vm.createContext(sandbox);
for (const f of ["soxl-data.js", "sector-data.js", "drawdown-data.js",
                 "correlation-data.js", "vol-data.js", "dcf-data.js",
                 "vix-term-data.js", "kelly-data.js",
                 "app.js", "risk.js", "wave3.js"]) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}
check("app.js + risk.js + wave3.js ejecutan sin error con stub DOM", true);

const dc = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/dcf_summary.json")));
const vx = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/vix_term_summary.json")));
const ke = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/kelly_summary.json")));
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("intro DCF cita valor base", els["dcf-intro"].innerHTML.includes(fmt(dc.base.value_per_share, 2)));
check("intro DCF cita % valor terminal", els["dcf-intro"].innerHTML.includes(fmt(dc.base.tv_share_pct)));
check("intro DCF declara empresa ficticia", els["dcf-intro"].innerHTML.length > 0 &&
      els["dcf-facts"].textContent.includes("ilustrativo"));
check("readout DCF cita valor base", els["dcf-readout"].textContent.includes(fmt(dc.base.value_per_share, 2)));
check("intro VIX cita VIX9D y corte", els["vix-intro"].innerHTML.includes(fmt(vx.latest.values.VIX9D, 2)) &&
      els["vix-intro"].innerHTML.includes(vx.meta.cutoff));
check("intro VIX cita % contango", els["vix-intro"].innerHTML.includes(fmt(vx.stats.pct_days_contango_slope_pos)));
check("intro Kelly cita f*", els["kelly-intro"].innerHTML.includes(fmt(ke.kelly_f_star, 2)));
check("intro Kelly cita DD f=1", els["kelly-intro"].innerHTML.includes(
  fmt(ke.scaled_history.find(x => x.f === 1).max_drawdown_pct)));
check("facts Kelly cita semilla/fuente", els["kelly-mc-caption"].textContent.includes(String(ke.meta.seed)));

/* JS == Python: rejilla DCF completa y payoff de referencia */
const { dcfValue, payoff } = sandbox.FA_WAVE3;
let maxDiff = 0;
dc.grid_wacc_x_terminal.waccs.forEach((w, i) =>
  dc.grid_wacc_x_terminal.terminal_growths.forEach((gt, j) => {
    const v = dcfValue(dc.defaults.fcf0, dc.defaults.growth, w, gt,
                       dc.defaults.years, dc.defaults.shares).perShare;
    maxDiff = Math.max(maxDiff, Math.abs(v - dc.grid_wacc_x_terminal.value_per_share[i][j]));
  }));
check("DCF JS == rejilla Python (117 celdas, dif < 1e-3)", maxDiff < 1e-3);
let payOk = true;
for (const s of ["call", "put", "straddle"])
  for (const [spot, expected] of Object.entries(vx.payoff_reference[s].at_spot))
    if (payoff(s, +spot, 100, 5) !== expected) payOk = false;
check("payoff JS == referencia Python", payOk);

/* series Kelly semanales */
const ks = sandbox.KELLY_DATA.weekly_series;
check("Kelly series longitudes", ["f0.25", "f0.5", "f1.0"].every(
  k => ks[k].length === ks.dates.length && ks[k].every(Number.isFinite)));
check("Kelly fechas crecientes", ks.dates.every((d, i) => i === 0 || d > ks.dates[i - 1]));

/* interacción: sliders, segmentado payoff, checkboxes VIX, resize */
try {
  els["dcf-wacc"].value = "9"; els["dcf-wacc"]._ev.input();
  check("slider WACC recalcula DCF al alza",
        els["dcf-readout"].textContent.includes(fmt(dc.shocks.wacc_menos_1pp[0], 2)));
  els["payoff-seg"].children[2]._ev.click();       // straddle
  check("payoff straddle equilibrio 90/110",
        els["payoff-readout"].textContent.includes("90") &&
        els["payoff-readout"].textContent.includes("110"));
  els["pay-spot"].value = "120"; els["pay-spot"]._ev.input();
  check("payoff straddle a 120 = +10", els["payoff-readout"].textContent.includes(fmt(10, 2)));
  els["vix-crisis"].checked = false; els["vix-crisis"]._ev.change();
  els["kelly-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 3 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

console.log(failures ? failures + " FALLOS" : "Validación ola 3: todo OK");
process.exit(failures ? 1 : 0);
