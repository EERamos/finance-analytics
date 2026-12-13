"use strict";
/* Validación web ola 11 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-10 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 11 JS == Python.
   Uso: node tests/validate_wave11.js  (exit != 0 si algo falla) */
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
  "housing-data.js", "sentiment-data.js", "margin-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}


check("olas 1-11 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const rec = load("recession_summary.json"), hou = load("housing_summary.json"),
      sen = load("sentiment_summary.json"), mar = load("margin_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición XLI-XLIV con cifras",
  els["strip-recesion"].textContent.includes(fmt(rec.current.unrate_pct, 1)) &&
  els["strip-vivienda"].textContent.includes(fmt(hou.current.starts_k_saar, 0)) &&
  els["strip-sentimiento"].textContent.includes(fmt(sen.current.level, 0)) &&
  els["strip-margen"].textContent.includes(fmt(mar.current.debit_bn_usd, 0)));
check("intro recesión declara NBER ex post y Sahm",
  els["rec-intro"].innerHTML.includes("ex post") &&
  els["rec-intro"].innerHTML.includes(fmt(rec.current.unrate_pct, 1)));
check("intro vivienda: máximo 1972, no 2006",
  els["hou-intro"].innerHTML.includes("1972") &&
  els["hou-intro"].innerHTML.includes(fmt(hou.current.mortgage30_pct, 2)));
check("intro sentimiento declara muestra extrema corta",
  els["sen-intro"].innerHTML.includes("Muestra extrema corta") &&
  els["sen-intro"].innerHTML.includes(fmt(sen.current.level, 1)));
check("intro margen declara nominal sin escalar",
  els["mar-intro"].innerHTML.includes("Nominal sin escalar") &&
  els["mar-intro"].innerHTML.includes(fmt(mar.current.debit_bn_usd, 0)));

/* JS == Python: escenarios Sahm, cuota, sentimiento, margen */
const W11 = sandbox.FA_WAVE11;
let sahmOk = true;
for (const g of rec.scenario_grid) {
  if (Math.abs(W11.sahmScenario(g.unrate_pct) - g.sahm_pp) > 0.001) sahmOk = false;
}
check("escenario Sahm JS == Python (paro 3-8%)", sahmOk);
let payOk = true;
for (const g of hou.scenario_grid) {
  if (Math.abs(W11.paymentPer100k(g.rate_pct) - g.payment_per_100k) > 0.01) payOk = false;
}
check("cuota hipoteca JS == Python (3-10%)", payOk);
let senOk = true;
for (const g of sen.scenario_grid) {
  if (Math.abs(W11.sentimentRegime(g.level).spy_fwd_median_pct
               - g.spy_fwd_median_pct) > 0.001) senOk = false;
}
check("régimen sentimiento JS == Python (40-110)", senOk);
let marOk = true;
for (const g of mar.scenario_grid) {
  if (Math.abs(W11.impliedMarginBn(g.change_pct) - g.implied_bn_usd) > 0.11) marOk = false;
}
check("nivel margen implícito JS == Python (-40..+40%)", marOk);

const recS = sandbox.RECESSION_DATA.series, houS = sandbox.HOUSING_DATA.series,
      senS = sandbox.SENTIMENT_DATA.series, marS = sandbox.MARGIN_DATA.series;
check("series ola 11 alineadas",
  recS.unrate.length === recS.dates.length &&
  houS.starts.length === houS.dates.length &&
  senS.sentiment.length === senS.dates.length &&
  marS.debit_bn.length === marS.dates.length);

try {
  els["rec-scenario"].value = "5"; els["rec-scenario"]._ev.input();
  const g5 = rec.scenario_grid.find(g => g.unrate_pct === 5);
  check("slider paro 5% reproduce Sahm Python",
    els["rec-readout"].textContent.includes(fmt(g5.sahm_pp, 2)));
  els["rec-scenario"].value = "4"; els["rec-scenario"]._ev.input();
  els["hou-scenario"].value = "7"; els["hou-scenario"]._ev.input();
  const g7 = hou.scenario_grid.find(g => g.rate_pct === 7);
  check("slider hipoteca 7% reproduce cuota Python",
    els["hou-readout"].textContent.includes(fmt(g7.payment_per_100k, 2)));
  els["hou-scenario"].value = "5"; els["hou-scenario"]._ev.input();
  els["sen-scenario"].value = "50"; els["sen-scenario"]._ev.input();
  check("slider sentimiento 50 reproduce mediana Python",
    els["sen-readout"].textContent.includes(
      fmt(sen.scenario_grid[1].spy_fwd_median_pct, 1)));
  els["sen-scenario"].value = "90"; els["sen-scenario"]._ev.input();
  els["mar-scenario"].value = "-20"; els["mar-scenario"]._ev.input();
  const gm20 = mar.scenario_grid.find(g => g.change_pct === -20);
  check("slider margen -20% reproduce nivel Python",
    els["mar-readout"].textContent.includes(fmt(gm20.implied_bn_usd, 1)));
  els["mar-scenario"].value = "0"; els["mar-scenario"]._ev.input();
  els["rec-show-sahm"].checked = false; els["rec-show-sahm"]._ev.change();
  els["hou-show-permits"].checked = false; els["hou-show-permits"]._ev.change();
  els["sen-show-median"].checked = false; els["sen-show-median"]._ev.change();
  els["mar-show-free"].checked = false; els["mar-show-free"]._ev.change();
  els["rec-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["hou-chart"]._ev.mousemove({ clientX: 450 });
  els["sen-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["mar-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 11 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XLI-XLIV + riesgos XLV",
  ["XLI.", "XLII.", "XLIII.", "XLIV.", "XLV."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 8 en CSS", css.includes("ola 11") && css.includes("polish 8"));
check("scripts defer ola 11",
  ["recession-data.js", "housing-data.js", "sentiment-data.js",
   "margin-data.js", "wave11.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));

console.log(failures ? failures + " FALLOS" : "Validación ola 11: todo OK");
process.exit(failures ? 1 : 0);
