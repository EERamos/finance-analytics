"use strict";
/* Validación web ola 15 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-14 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 15 JS == Python.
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
  "tailhedge-data.js", "fiscal-data.js", "trade-data.js",
  "cleanenergy-data.js", "bondequity-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-15 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const fsx = load("fiscal_summary.json"), tr = load("trade_summary.json"),
      ce = load("cleanenergy_summary.json"), be = load("bondequity_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición LIX-LXII con cifras",
  els["strip-fiscal"].textContent.includes(fmt(fsx.current.debt.current, 0)) &&
  els["strip-trade"].textContent.includes(fmt(tr.current.balance_gdp_pct, 1)) &&
  els["strip-clean"].textContent.includes(fmt(ce.assets.ICLN.multiple, 2)) &&
  els["strip-bondeq"].textContent.includes(fmt(be.current.roll36_percentile, 0)));
check("intro fiscal declara deuda e interés compuesto",
  els["fs-intro"].innerHTML.includes(fmt(fsx.current.debt.current, 1)) &&
  els["fs-intro"].innerHTML.includes("interés compuesto"));
check("intro comercio declara balanza y rezago corto",
  els["tr-intro"].innerHTML.includes(fmt(tr.current.import_price_yoy_pct, 1)) &&
  els["tr-intro"].innerHTML.includes("rezago"));
check("intro energía limpia declara múltiplos relativos",
  els["ce-intro"].innerHTML.includes(fmt(ce.assets.TAN.multiple, 2)) &&
  els["ce-intro"].innerHTML.includes("transición"));
check("intro bono-acción enlaza régimen XXXVI",
  els["be-intro"].innerHTML.includes("XXXVI") &&
  els["be-intro"].innerHTML.includes(fmt(be.regimes[3].corr_spy_ief, 2)));

/* JS == Python: sensibilidad fiscal, buckets comercio, mezcla limpia,
   régimen bono-acción */
const W15 = sandbox.FA_WAVE15;
let fsOk = true;
for (const g of fsx.scenario_grid) {
  const r = W15.fiscalRow(g.delta_pp);
  if (Math.abs(r.new_interest_revenue_pct -
      g.new_interest_revenue_pct) > 0.001) fsOk = false;
}
check("sensibilidad fiscal JS == Python (-2..+3 pp)", fsOk);
let trOk = true;
for (const g of tr.scenario_grid) {
  const r = W15.tradeRow(g.import_yoy_pct);
  if (r.bucket !== g.bucket ||
      Math.abs(r.cpi_fwd6_median_pct - g.cpi_fwd6_median_pct) > 0.001)
    trOk = false;
}
check("bucket importación JS == Python (-5..15%)", trOk);
let ceOk = true;
for (const g of ce.scenario_grid) {
  const r = W15.cleanRow(g.clean_weight_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.max_dd_pct - g.max_dd_pct) > 0.001) ceOk = false;
}
check("mezcla limpia JS == Python (0-100%)", ceOk);
let beOk = true;
for (const g of be.scenario_grid) {
  const r = W15.bondRow(g.inflation_pct);
  if (r.regime !== g.regime ||
      Math.abs(r.corr_spy_ief - g.corr_spy_ief) > 0.001) beOk = false;
}
check("régimen bono-acción JS == Python (0-8%)", beOk);

const fsS = sandbox.FISCAL_DATA.series, trS = sandbox.TRADE_DATA.series,
      ceS = sandbox.CLEANENERGY_DATA.series, beS = sandbox.BONDEQUITY_DATA.series;
check("series ola 15 alineadas",
  fsS.debt_gdp.length === fsS.dates.length &&
  trS.import_yoy.length === trS.dates.length &&
  ceS.xle.length === ceS.dates.length &&
  beS.roll_corr36.length === beS.dates.length &&
  beS.roll_corr36_tlt.length === beS.dates.length);

try {
  els["fs-scenario"].value = "1"; els["fs-scenario"]._ev.input();
  check("slider fiscal +1pp reproduce rejilla Python",
    els["fs-readout"].textContent.includes(fmt(28.94, 1)));
  els["fs-scenario"].value = "0"; els["fs-scenario"]._ev.input();
  els["tr-scenario"].value = "10"; els["tr-scenario"]._ev.input();
  const tb = tr.scenario_grid.find(g => g.import_yoy_pct === 10);
  check("slider importación 10% reproduce bucket Python",
    els["tr-readout"].textContent.includes(tb.bucket));
  els["tr-scenario"].value = "4"; els["tr-scenario"]._ev.input();
  els["ce-scenario"].value = "50"; els["ce-scenario"]._ev.input();
  check("slider limpia 50% reproduce mezcla Python",
    els["ce-readout"].textContent.includes(fmt(ce.scenario_grid[5].multiple, 2)));
  els["ce-scenario"].value = "0"; els["ce-scenario"]._ev.input();
  els["be-scenario"].value = "8"; els["be-scenario"]._ev.input();
  check("slider inflación 8% reproduce régimen Python",
    els["be-readout"].textContent.includes("Muy alta"));
  els["be-scenario"].value = "3"; els["be-scenario"]._ev.input();
  els["fs-show-deficit"].checked = false; els["fs-show-deficit"]._ev.change();
  els["tr-show-cpi"].checked = false; els["tr-show-cpi"]._ev.change();
  els["ce-show-tan"].checked = false; els["ce-show-tan"]._ev.change();
  els["be-show-tlt"].checked = false; els["be-show-tlt"]._ev.change();
  els["fs-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["tr-chart"]._ev.mousemove({ clientX: 450 });
  els["ce-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["be-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 15 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones LIX-LXII (riesgos renumerados en ola 16)",
  ["LIX.", "LX.", "LXI.", "LXII."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 12 en CSS", css.includes("ola 15") && css.includes("polish 12"));
check("scripts defer ola 15",
  ["fiscal-data.js", "trade-data.js", "cleanenergy-data.js",
   "bondequity-data.js", "wave15.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 15: todo OK");
process.exit(failures ? 1 : 0);
