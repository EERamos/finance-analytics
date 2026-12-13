"use strict";
/* Validación web ola 9 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-8 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios efectivo/crédito JS == Python.
   Uso: node tests/validate_wave9.js  (exit != 0 si algo falla) */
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
  "coveredcall-data.js", "credit-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}


check("olas 1-9 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const intl = load("international_summary.json"),
      cash = load("cash_summary.json"),
      cc = load("coveredcall_summary.json"),
      cred = load("credit_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });
const intSpy = intl.rows.find(r => r.key === "spy100");
const jepi = cc.jepi_block.solo.find(r => r.ticker === "JEPI");

check("tira edición XXXII-XXXV con cifras",
  els["strip-internacional"].textContent.includes(fmt(intSpy.cagr_pct, 1)) &&
  els["strip-efectivo"].textContent.includes(fmt(cash.current.nominal_monthly_pct, 1)) &&
  els["strip-coveredcall"].textContent.includes(fmt(jepi.cagr_pct, 1)) &&
  els["strip-credito"].textContent.includes(fmt(cred.hy_oas_current_pp, 2)));
check("intro internacional: múltiplo SPY y coste de diversificar",
  els["int-intro"].innerHTML.includes(fmt(intSpy.final_multiple, 2)) &&
  els["int-intro"].innerHTML.includes(intl.meta.common_start));
check("intro efectivo: nominal/inflación/real al corte",
  els["cash-intro"].innerHTML.includes(fmt(cash.current.nominal_monthly_pct, 2)) &&
  els["cash-intro"].innerHTML.includes(fmt(cash.current.inflation_yoy_pct, 2)));
check("intro covered call declara hueco GFC de JEPI",
  els["cc-intro"].innerHTML.includes("GFC") &&
  els["cc-intro"].innerHTML.includes(fmt(jepi.cagr_pct, 2)));
check("intro crédito declara OAS ~3 años por licencia",
  els["cred-intro"].innerHTML.includes("licencia") &&
  els["cred-intro"].innerHTML.includes(fmt(cred.current.baa10y_pp, 2)));

/* JS == Python: escenarios efectivo (Fisher) y crédito (breakeven) */
const { cashRealFisher, breakevenDefault } = sandbox.FA_WAVE9;
let cashOk = true;
for (const g of cash.scenario_grid) {
  if (Math.abs(cashRealFisher(g.inflation_pct) - g.real_fisher_pct) > 0.001)
    cashOk = false;
}
check("escenario efectivo JS == Python (rejilla 0-8%)", cashOk);
let credOk = true;
for (const g of cred.scenario_grid_hy) {
  if (Math.abs(breakevenDefault(g.lgd_pct) - g.breakeven_default_pct) > 0.001)
    credOk = false;
}
check("breakeven impago JS == Python (LGD 30-80%)", credOk);

/* series alineadas */
const intS = sandbox.INTERNATIONAL_DATA.series;
const cashS = sandbox.CASH_DATA.series;
const ccS = sandbox.COVEREDCALL_DATA.series.jepi;
const credS = sandbox.CREDIT_DATA.series;
check("series ola 9 alineadas",
  intS.spy100.length === intS.dates.length &&
  cashS.real.length === cashS.dates.length &&
  ccS.jepi.length === ccS.dates.length &&
  credS.baa.length === credS.dates.length);

/* interacción */
try {
  els["int-pct"].value = "50"; els["int-pct"]._ev.input();
  const g50 = intl.grid_intl.find(g => g.intl_pct === 50);
  check("slider intl 50% reproduce rejilla Python",
    els["int-readout"].textContent.includes(fmt(g50.cagr_pct, 2)));
  els["int-pct"].value = "40"; els["int-pct"]._ev.input();
  els["cc-pct"].value = "100"; els["cc-pct"]._ev.input();
  const g100 = cc.grids.spy_jepi.find(g => g.cc_pct === 100);
  check("slider JEPI 100% reproduce rejilla Python",
    els["cc-readout"].textContent.includes(fmt(g100.cagr_pct, 2)));
  els["cc-pct"].value = "50"; els["cc-pct"]._ev.input();
  els["cash-inflation"].value = "6"; els["cash-inflation"]._ev.input();
  const g6 = cash.scenario_grid.find(g => g.inflation_pct === 6);
  check("slider inflación 6% reproduce escenario Python",
    els["cash-readout"].textContent.includes(fmt(Math.abs(g6.real_fisher_pct), 2)));
  els["cash-inflation"].value = "3"; els["cash-inflation"]._ev.input();
  els["cred-lgd"].value = "30"; els["cred-lgd"]._ev.input();
  const g30 = cred.scenario_grid_hy.find(g => g.lgd_pct === 30);
  check("slider LGD 30% reproduce breakeven Python",
    els["cred-readout"].textContent.includes(fmt(g30.breakeven_default_pct, 2)));
  els["cred-lgd"].value = "60"; els["cred-lgd"]._ev.input();
  els["int-show-fifty"].checked = true; els["int-show-fifty"]._ev.change();
  els["cash-show-real"].checked = false; els["cash-show-real"]._ev.change();
  els["cc-show-jepi"].checked = false; els["cc-show-jepi"]._ev.change();
  els["cred-show-aaa"].checked = false; els["cred-show-aaa"]._ev.change();
  els["int-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["cash-chart"]._ev.mousemove({ clientX: 450 });
  els["cc-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["cred-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 9 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

/* HTML/CSS */
const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XXXII-XXXV + riesgos XXXVI",
  ["XXXII.", "XXXIII.", "XXXIV.", "XXXV.", "XXXVI."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 6 en CSS", css.includes("ola 9") && css.includes("caption{max-width"));
check("scripts defer ola 9",
  ["international-data.js", "cash-data.js", "coveredcall-data.js",
   "credit-data.js", "wave9.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));

console.log(failures ? failures + " FALLOS" : "Validación ola 9: todo OK");
process.exit(failures ? 1 : 0);
