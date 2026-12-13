"use strict";
/* Validación web ola 12 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-10 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 12 JS == Python.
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
  "smallvalue-data.js", "oil-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-12 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const tp = load("termpremium_summary.json"), erp = load("erp_summary.json"),
      sv = load("smallvalue_summary.json"), oil = load("oil_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición XLV-XLVIII con cifras",
  els["strip-termp"].textContent.includes(fmt(tp.current.t10y2y_pp, 2)) &&
  els["strip-erp"].textContent.includes(fmt(erp.current.spy_div_yield_pct, 2)) &&
  els["strip-smallvalue"].textContent.includes(fmt(Math.abs(sv.current.small.vs_peak_pct), 0)) &&
  els["strip-oil"].textContent.includes(fmt(oil.current.wti_usd, 0)));
check("intro prima plazo declara modelo ACM y falsa alarma",
  els["tp-intro"].innerHTML.includes("estimación de modelo") &&
  els["tp-intro"].innerHTML.includes("falsa alarma") &&
  els["tp-intro"].innerHTML.includes(fmt(tp.current.term_premium_pct, 2)));
check("intro prima riesgo declara CAPE detenido y sin buyback",
  els["erp-intro"].innerHTML.includes("no se finge un CAPE actual") &&
  els["erp-intro"].innerHTML.includes(fmt(erp.current.required_g_to_match_bond_pct, 2)));
check("intro small/value declara ratios bajo pico",
  els["sv-intro"].innerHTML.includes(fmt(Math.abs(sv.current.value.vs_peak_pct), 1)));
check("intro petróleo declara cobertura parcial XLE",
  els["oil-intro"].innerHTML.includes("cubre el petróleo, no la bolsa") &&
  els["oil-intro"].innerHTML.includes(fmt(oil.current.wti_usd, 2)));

/* JS == Python: escenarios prima plazo, Gordon, mezcla, bucket */
const W12 = sandbox.FA_WAVE12;
let tpOk = true;
for (const g of tp.scenario_grid) {
  if (Math.abs(W12.implied10y(g.term_premium_pct) - g.implied_10y_pct) > 0.001) tpOk = false;
}
check("escenario prima plazo JS == Python (-1..2,5%)", tpOk);
let erpOk = true;
for (const g of erp.scenario_grid) {
  if (Math.abs(W12.gordonErp(g.growth_pct) - g.erp_vs_10y_pp) > 0.001) erpOk = false;
}
check("escenario Gordon JS == Python (g 0-8%)", erpOk);
let svOk = true;
for (const g of sv.blend_grid) {
  if (W12.blendRow(g.iwm_weight_pct).cagr_pct !== g.cagr_pct) svOk = false;
}
check("mezcla IWM/SPY JS == Python (0-100%)", svOk);
let oilOk = true;
for (const g of oil.scenario_grid) {
  const b = W12.oilBucket(g.shock_pct);
  if (b.bucket !== g.bucket ||
      Math.abs(b.spy_same_median_pct - g.spy_same_median_pct) > 0.001) oilOk = false;
}
check("bucket petróleo JS == Python (-30..+40%)", oilOk);

const tpS = sandbox.TERMP_DATA.series, erpS = sandbox.ERP_DATA.series,
      svS = sandbox.SMALLVALUE_DATA.series, oilS = sandbox.OIL_DATA.series;
check("series ola 12 alineadas",
  tpS.t10y2y.length === tpS.dates.length &&
  erpS.cape.length === erpS.years.length &&
  svS.iwm_spy.length === svS.dates.length &&
  oilS.wti.length === oilS.dates.length);

try {
  els["tp-scenario"].value = "0"; els["tp-scenario"]._ev.input();
  check("slider prima 0 reproduce expectativas Python",
    els["tp-readout"].textContent.includes(fmt(tp.current.expectations_pct, 2)));
  els["tp-scenario"].value = "0.5"; els["tp-scenario"]._ev.input();
  els["erp-scenario"].value = "4"; els["erp-scenario"]._ev.input();
  check("slider g=4 reproduce prima Python",
    els["erp-readout"].textContent.includes(fmt(Math.abs(erp.current.erp_at_g4_pp), 2)));
  els["erp-scenario"].value = "4"; els["erp-scenario"]._ev.input();
  els["sv-scenario"].value = "30"; els["sv-scenario"]._ev.input();
  const g30 = sv.blend_grid.find(g => g.iwm_weight_pct === 30);
  check("slider IWM 30% reproduce CAGR Python",
    els["sv-readout"].textContent.includes(fmt(g30.cagr_pct, 2)));
  els["oil-scenario"].value = "20"; els["oil-scenario"]._ev.input();
  const b20 = oil.scenario_grid.find(g => g.shock_pct === 20);
  check("slider shock +20% reproduce bucket Python",
    els["oil-readout"].textContent.includes(b20.bucket));
  els["oil-scenario"].value = "0"; els["oil-scenario"]._ev.input();
  els["tp-show-tp"].checked = false; els["tp-show-tp"]._ev.change();
  els["erp-show-div"].checked = false; els["erp-show-div"]._ev.change();
  els["sv-show-value"].checked = false; els["sv-show-value"]._ev.change();
  els["oil-show-wti"].checked = false; els["oil-show-wti"]._ev.change();
  els["tp-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["erp-chart"]._ev.mousemove({ clientX: 450 });
  els["sv-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["oil-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 12 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XLV-XLVIII + riesgos XLIX",
  ["XLV.", "XLVI.", "XLVII.", "XLVIII.", "XLIX."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 9 en CSS", css.includes("ola 12") && css.includes("polish 9"));
check("scripts defer ola 12",
  ["termp-data.js", "erp-data.js", "smallvalue-data.js",
   "oil-data.js", "wave12.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 12: todo OK");
process.exit(failures ? 1 : 0);
