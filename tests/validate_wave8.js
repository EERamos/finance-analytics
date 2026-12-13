"use strict";
/* Validación web ola 8 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-7 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenario TIPS JS == Python.
   Uso: node tests/validate_wave8.js  (exit != 0 si algo falla) */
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
  "tips-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}

check("olas 1-8 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const sea = load("seasonality_summary.json"),
      rei = load("reitcommodity_summary.json"),
      con = load("convertible_summary.json"),
      tip = load("tips_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });
const seaBh = sea.strategies.find(s => s.key === "bh");
const reiBase = rei.rows.find(r => r.key === "base6040");
const cwb = con.solo.find(r => r.ticker === "CWB");

check("tira edición XXVIII-XXXI con cifras",
  els["strip-estacionalidad"].textContent.includes(fmt(sea.halves.welch_t, 1)) &&
  els["strip-reit"].textContent.includes(fmt(reiBase.sharpe, 2)) &&
  els["strip-convertibles"].textContent.includes(fmt(cwb.cagr_pct, 1)) &&
  els["strip-tips"].textContent.includes(fmt(tip.current.breakeven10_pct, 2)));
check("intro estacionalidad: múltiplo B&H y t no significativo",
  els["sea-intro"].innerHTML.includes(fmt(seaBh.final_multiple, 1)) &&
  els["sea-intro"].innerHTML.includes(fmt(sea.halves.welch_t, 2)));
check("intro REIT: CAGR 60/40 y beta VNQ",
  els["rei-intro"].innerHTML.includes(fmt(reiBase.cagr_pct, 2)) &&
  els["rei-intro"].innerHTML.includes(
    fmt(rei.solo.find(r => r.ticker === "VNQ").beta_vs_spy, 2)));
check("intro convertibles declara hueco GFC de CWB",
  els["con-intro"].innerHTML.includes("GFC") &&
  els["con-intro"].innerHTML.includes(fmt(cwb.cagr_pct, 2)));
check("intro TIPS: nominal/real/breakeven al corte",
  els["tip-intro"].innerHTML.includes(fmt(tip.current.nominal10_pct, 2)) &&
  els["tip-intro"].innerHTML.includes(fmt(tip.current.real10_pct, 2)) &&
  els["tip-intro"].innerHTML.includes(tip.meta.asof));

/* JS == Python: escenario TIPS en toda la rejilla */
const { scenarioExcess } = sandbox.FA_WAVE8;
let tipOk = true;
for (const g of tip.scenario_grid) {
  if (Math.abs(scenarioExcess(g.inflation_pct) - g.excess_pp_per_year) > 0.001)
    tipOk = false;
}
check("escenario TIPS JS == Python (rejilla 0-6%)", tipOk);

/* series alineadas */
const seaS = sandbox.SEASONALITY_DATA.series;
check("series estacionalidad alineadas y positivas",
  ["bh", "nov_abr", "may_oct"].every(k =>
    seaS[k].length === seaS.dates.length && seaS[k].every(v => v > 0)));
const tipS = sandbox.TIPS_DATA.series;
check("serie TIPS mensual alineada",
  tipS.nominal10.length === tipS.dates.length &&
  tipS.real10.length === tipS.dates.length &&
  tipS.breakeven10.length === tipS.dates.length);
const reiS = sandbox.REITCOMMODITY_DATA.series;
const conS = sandbox.CONVERTIBLE_DATA.series;
check("series carteras alineadas",
  reiS.base6040.length === reiS.dates.length &&
  conS.base6040.length === conS.dates.length);

/* interacción */
try {
  els["rei-dbc"].value = "20"; els["rei-dbc"]._ev.input();
  const g20 = rei.grid_dbc.find(g => g.pct === 20);
  check("slider DBC 20% reproduce rejilla Python",
    els["rei-readout"].textContent.includes(fmt(g20.cagr_pct, 2)));
  els["rei-dbc"].value = "10"; els["rei-dbc"]._ev.input();
  els["con-cwb"].value = "40"; els["con-cwb"]._ev.input();
  const g40 = con.grid_cwb.find(g => g.cwb_pct === 40);
  check("slider CWB 40% reproduce rejilla Python",
    els["con-readout"].textContent.includes(fmt(g40.cagr_pct, 2)));
  els["con-cwb"].value = "20"; els["con-cwb"]._ev.input();
  els["tip-inflation"].value = "4"; els["tip-inflation"]._ev.input();
  const g4 = tip.scenario_grid.find(g => g.inflation_pct === 4);
  check("slider inflación 4% reproduce escenario Python",
    els["tip-readout"].textContent.includes(fmt(Math.abs(g4.excess_pp_per_year), 2)));
  els["tip-inflation"].value = "2.5"; els["tip-inflation"]._ev.input();
  els["sea-show-summer"].checked = true; els["sea-show-summer"]._ev.change();
  els["rei-show-both"].checked = true; els["rei-show-both"]._ev.change();
  els["con-show-spy"].checked = true; els["con-show-spy"]._ev.change();
  els["tip-show-be"].checked = false; els["tip-show-be"]._ev.change();
  els["sea-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["rei-chart"]._ev.mousemove({ clientX: 450 });
  els["con-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["tip-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 8 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

/* HTML/CSS */
const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XXVIII-XXXI + riesgos XXXII",
  ["XXVIII.", "XXIX.", "XXX.", "XXXI.", "XXXII."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 5: barras estacionales + print sin tira en CSS",
  css.includes("sea-bars") && css.includes("ola 8"));
check("scripts defer ola 8",
  ["seasonality-data.js", "reitcommodity-data.js", "convertible-data.js",
   "tips-data.js", "wave8.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));

console.log(failures ? failures + " FALLOS" : "Validación ola 8: todo OK");
process.exit(failures ? 1 : 0);
