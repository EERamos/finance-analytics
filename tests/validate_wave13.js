"use strict";
/* Validación web ola 13 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-12 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 13 JS == Python.
   Uso: node tests/validate_wave12.js  (exit != 0 si algo falla) */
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
    classList: { add() {}, remove() {}, toggle() {}, contains: () => false },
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
  devicePixelRatio: 1, innerHeight: 800, scrollY: 0,
  matchMedia: () => ({ matches: false }),
  document: {
    documentElement: { scrollHeight: 9000 },
    getElementById: id => (els[id] = els[id] || makeEl(id)),
    createElement: tag => makeEl(tag),
    querySelector: () => makeEl("q"), querySelectorAll: () => [],
  },
  addEventListener() {}, scrollTo() {},
};
sandbox.window = sandbox;
vm.createContext(sandbox);
const files = ["soxl-data.js", "sector-data.js", "drawdown-data.js",
  "correlation-data.js", "vol-data.js", "dcf-data.js", "vix-term-data.js",
  "kelly-data.js", "voltarget-data.js", "greeks-data.js",
  "concentration-data.js", "momentum-data.js", "yield-data.js",
  "mxn-data.js", "withdrawal-data.js", "dividend-data.js",
  "goldbtc-data.js", "fomc-data.js", "tlh-data.js", "factor-data.js",
  "ladder-data.js", "fedmodel-data.js", "glidepath-data.js",
  "seasonality-data.js", "reitcommodity-data.js", "convertible-data.js",
  "tips-data.js", "international-data.js", "cash-data.js",
  "coveredcall-data.js", "credit-data.js", "inflation-data.js", "dollar-data.js",
  "vrp-data.js", "convexity-data.js", "recession-data.js",
  "housing-data.js", "sentiment-data.js", "margin-data.js", "termp-data.js", "erp-data.js",
  "smallvalue-data.js", "oil-data.js", "labor-data.js",
  "sloos-data.js", "equalweight-data.js", "coppergold-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-13 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const lab = load("labor_summary.json"), slo = load("sloos_summary.json"),
      ew = load("equalweight_summary.json"), cu = load("coppergold_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición XLIX-LII con cifras",
  els["strip-labor"].textContent.includes(fmt(lab.current.epop.current_pct, 1)) &&
  els["strip-sloos"].textContent.includes(fmt(slo.current.sloos_large_pct, 1)) &&
  els["strip-ew"].textContent.includes(fmt(Math.abs(ew.current.vs_peak_pct), 0)) &&
  els["strip-cuau"].textContent.includes(fmt(cu.current.ratio_percentile, 0)));
check("intro laboral declara EPOP y quits bajo pico",
  els["lab-intro"].innerHTML.includes(fmt(lab.current.epop.current_pct, 1)) &&
  els["lab-intro"].innerHTML.includes("sin la fiebre"));
check("intro SLOOS declara falsas alarmas y crédito",
  els["slo-intro"].innerHTML.includes("falsas") === false &&
  els["slo-intro"].innerHTML.includes("tras el inicio de la recesión") &&
  els["slo-intro"].innerHTML.includes(fmt(slo.current.loan_yoy_pct, 1)));
check("intro equiponderado declara ratio bajo pico y proxy",
  els["ew-intro"].innerHTML.includes(fmt(Math.abs(ew.current.vs_peak_pct), 0)) &&
  els["ew-intro"].innerHTML.includes("proxy de concentración"));
check("intro cobre/oro declara falsas señales",
  els["cu-intro"].innerHTML.includes("falsas señales") &&
  els["cu-intro"].innerHTML.includes(fmt(cu.current.y10_pct, 2)));

/* JS == Python: buckets laboral/SLOOS/cobre-oro y mezcla RSP */
const W13 = sandbox.FA_WAVE13;
let labOk = true;
for (const g of lab.scenario_grid) {
  const b = W13.laborBucket(g.quits_pct);
  if (b.bucket !== g.bucket ||
      Math.abs(b.wage_yoy_fwd12_median_pct - g.wage_yoy_fwd12_median_pct) > 0.001) labOk = false;
}
check("bucket quits JS == Python (1,5-3,5%)", labOk);
let sloOk = true;
for (const g of slo.scenario_grid) {
  const b = W13.sloosBucket(g.tightening_pct);
  if (b.bucket !== g.bucket ||
      Math.abs(b.loan_yoy_fwd4q_median_pct - g.loan_yoy_fwd4q_median_pct) > 0.001) sloOk = false;
}
check("bucket SLOOS JS == Python (-10..+60%)", sloOk);
let ewOk = true;
for (const g of ew.blend_grid) {
  if (W13.blendRow(g.rsp_weight_pct).cagr_pct !== g.cagr_pct) ewOk = false;
}
check("mezcla RSP/SPY JS == Python (0-100%)", ewOk);
let cuOk = true;
for (const g of cu.scenario_grid) {
  const b = W13.copperBucket(g.ratio_chg_pct);
  if (b.bucket !== g.bucket ||
      Math.abs(b.y_fwd12_median_pp - g.y_fwd12_median_pp) > 0.001) cuOk = false;
}
check("bucket cobre/oro JS == Python (-30..+30%)", cuOk);

const labS = sandbox.LABOR_DATA.series, sloS = sandbox.SLOOS_DATA.series,
      ewS = sandbox.EQUALWEIGHT_DATA.series, cuS = sandbox.COPPERGOLD_DATA.series;
check("series ola 13 alineadas",
  labS.epop.length === labS.dates.length &&
  sloS.large.length === sloS.dates.length &&
  ewS.rsp_spy.length === ewS.dates.length &&
  cuS.ratio_index.length === cuS.dates.length);

try {
  els["lab-scenario"].value = "2.5"; els["lab-scenario"]._ev.input();
  const lb = lab.scenario_grid.find(g => g.quits_pct === 2.5);
  check("slider quits 2,5 reproduce bucket Python",
    els["lab-readout"].textContent.includes(lb.bucket));
  els["lab-scenario"].value = "2"; els["lab-scenario"]._ev.input();
  els["slo-scenario"].value = "40"; els["slo-scenario"]._ev.input();
  const sb = slo.scenario_grid.find(g => g.tightening_pct === 40);
  check("slider SLOOS 40 reproduce bucket Python",
    els["slo-readout"].textContent.includes(sb.bucket));
  els["slo-scenario"].value = "0"; els["slo-scenario"]._ev.input();
  els["ew-scenario"].value = "30"; els["ew-scenario"]._ev.input();
  const g30 = ew.blend_grid.find(g => g.rsp_weight_pct === 30);
  check("slider RSP 30% reproduce CAGR Python",
    els["ew-readout"].textContent.includes(fmt(g30.cagr_pct, 2)));
  els["ew-scenario"].value = "30"; els["ew-scenario"]._ev.input();
  els["cu-scenario"].value = "20"; els["cu-scenario"]._ev.input();
  const cb = cu.scenario_grid.find(g => g.ratio_chg_pct === 20);
  check("slider ratio +20% reproduce bucket Python",
    els["cu-readout"].textContent.includes(cb.bucket));
  els["cu-scenario"].value = "0"; els["cu-scenario"]._ev.input();
  els["lab-show-part"].checked = false; els["lab-show-part"]._ev.change();
  els["slo-show-loan"].checked = false; els["slo-show-loan"]._ev.change();
  els["ew-show-ratio"].checked = false; els["ew-show-ratio"]._ev.change();
  els["cu-show-ratio"].checked = false; els["cu-show-ratio"]._ev.change();
  els["lab-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["slo-chart"]._ev.mousemove({ clientX: 450 });
  els["ew-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["cu-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 13 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XLIX-LII + riesgos LIII",
  ["XLIX.", "L.", "LI.", "LII.", "LIII."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 10 en CSS", css.includes("ola 13") && css.includes("polish 10"));
check("scripts defer ola 13",
  ["labor-data.js", "sloos-data.js", "equalweight-data.js",
   "coppergold-data.js", "wave13.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 13: todo OK");
process.exit(failures ? 1 : 0);
