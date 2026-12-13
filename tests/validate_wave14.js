"use strict";
/* Validación web ola 14 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-12 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 14 JS == Python.
   Uso: node tests/validate_wave14.js  (exit != 0 si algo falla) */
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
  "household-data.js", "manufacturing-data.js", "mxncarry-data.js",
  "tailhedge-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-14 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const hh = load("household_summary.json"), mf = load("manufacturing_summary.json"),
      ca = load("mxncarry_summary.json"), ta = load("tailhedge_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición LIV-LVII con cifras",
  els["strip-household"].textContent.includes(fmt(hh.current.tdsp.current_pct, 1)) &&
  els["strip-manufacturing"].textContent.includes(fmt(mf.current.tcu_pct, 0)) &&
  els["strip-carry"].textContent.includes(fmt(ca.current.diff_pp, 1)) &&
  els["strip-tail"].textContent.includes(fmt(ta.current.vvix.current, 0)));
check("intro hogares declara TDSP y morosidad tardía",
  els["hh-intro"].innerHTML.includes(fmt(hh.current.tdsp.current_pct, 1)) &&
  els["hh-intro"].innerHTML.includes("después"));
check("intro manufactura declara NAPM retirado y forward",
  els["mf-intro"].innerHTML.includes("NAPM") &&
  els["mf-intro"].innerHTML.includes(fmt(mf.current.ipman_yoy_pct, 1)));
check("intro carry declara diferencial y peor mes",
  els["carry-intro"].innerHTML.includes(fmt(ca.current.diff_pp, 2)) &&
  els["carry-intro"].innerHTML.includes("ascensor"));
check("intro colas declara VVIX/SKEW caros sin anticipar",
  els["tail-intro"].innerHTML.includes(fmt(ta.current.skew.current, 0)) &&
  els["tail-intro"].innerHTML.includes("cara"));

/* JS == Python: buckets hogares/manufactura/colas y aritmética carry */
const W14 = sandbox.FA_WAVE14;
let hhOk = true;
for (const g of hh.scenario_grid) {
  const b = W14.householdBucket(g.card_delinq_pct);
  if (b.bucket !== g.bucket ||
      Math.abs(b.pct_recession_next8q - g.pct_recession_next8q) > 0.001) hhOk = false;
}
check("bucket tarjetas JS == Python (1,5-6%)", hhOk);
let mfOk = true;
for (const g of mf.scenario_grid) {
  const b = W14.manufacturingBucket(g.ipman_yoy_pct);
  if (b.bucket !== g.bucket ||
      Math.abs(b.spy_fwd12_median_pct - g.spy_fwd12_median_pct) > 0.001) mfOk = false;
}
check("bucket IPMAN JS == Python (-10..+6%)", mfOk);
let caOk = true;
for (const g of ca.scenario_grid) {
  const r = W14.carryRow(g.diff_pp);
  if (r.ret_dep_10_pct !== g.ret_dep_10_pct ||
      r.ret_dep_m10_pct !== g.ret_dep_m10_pct) caOk = false;
}
check("carry diferencial-depreciación JS == Python (0-10 pp)", caOk);
let taOk = true;
for (const g of ta.scenario_grid) {
  const b = W14.tailBucket(g.vvix);
  if (b.bucket !== g.bucket ||
      Math.abs(b.spy_fwd6m_median_pct - g.spy_fwd6m_median_pct) > 0.001) taOk = false;
}
check("bucket VVIX JS == Python (70-140)", taOk);

const hhS = sandbox.HOUSEHOLD_DATA.series, mfS = sandbox.MANUFACTURING_DATA.series,
      caS = sandbox.MXNCARRY_DATA.series, taS = sandbox.TAILHEDGE_DATA.series;
check("series ola 14 alineadas",
  hhS.tdsp.length === hhS.dates.length &&
  mfS.ip_yoy.length === mfS.dates.length &&
  caS.carry_equity.length === caS.dates.length &&
  taS.vvix.length === taS.dates.length);

try {
  els["hh-scenario"].value = "4"; els["hh-scenario"]._ev.input();
  const hb = hh.scenario_grid.find(g => g.card_delinq_pct === 4);
  check("slider tarjetas 4 reproduce bucket Python",
    els["hh-readout"].textContent.includes(hb.bucket));
  els["hh-scenario"].value = "3"; els["hh-scenario"]._ev.input();
  els["mf-scenario"].value = "-10"; els["mf-scenario"]._ev.input();
  const mb = mf.scenario_grid.find(g => g.ipman_yoy_pct === -10);
  check("slider IPMAN -10 reproduce bucket Python",
    els["mf-readout"].textContent.includes(mb.bucket));
  els["mf-scenario"].value = "2"; els["mf-scenario"]._ev.input();
  els["carry-scenario"].value = "6"; els["carry-scenario"]._ev.input();
  check("slider carry 6 pp reproduce aritmética Python",
    els["carry-readout"].textContent.includes("-4") ||
    els["carry-readout"].textContent.includes(fmt(-4, 0)));
  els["carry-scenario"].value = "2"; els["carry-scenario"]._ev.input();
  els["tail-scenario"].value = "140"; els["tail-scenario"]._ev.input();
  const tb = ta.scenario_grid.find(g => g.vvix === 140);
  check("slider VVIX 140 reproduce bucket Python",
    els["tail-readout"].textContent.includes(tb.bucket));
  els["tail-scenario"].value = "110"; els["tail-scenario"]._ev.input();
  els["hh-show-mdsp"].checked = false; els["hh-show-mdsp"]._ev.change();
  els["mf-show-dg"].checked = false; els["mf-show-dg"]._ev.change();
  els["carry-show-fx"].checked = false; els["carry-show-fx"]._ev.change();
  els["tail-show-skew"].checked = false; els["tail-show-skew"]._ev.change();
  els["hh-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["mf-chart"]._ev.mousemove({ clientX: 450 });
  els["carry-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["tail-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 14 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones LIV-LVII + riesgos LVIII",
  ["LIV.", "LV.", "LVI.", "LVII.", "LVIII."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 11 en CSS", css.includes("ola 14") && css.includes("polish 11"));
check("scripts defer ola 14",
  ["household-data.js", "manufacturing-data.js", "mxncarry-data.js",
   "tailhedge-data.js", "wave14.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 14: todo OK");
process.exit(failures ? 1 : 0);
