"use strict";
/* Validación web ola 20 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-19 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 20 JS == Python.
   Uso: node tests/validate_wave20.js  (exit != 0 si algo falla) */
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
  "cleanenergy-data.js", "bondequity-data.js", "productivity-data.js",
  "liquidity-data.js", "affordability-data.js", "intlyields-data.js",
  "consumercredit-data.js", "corpprofits-data.js", "emdebt-data.js",
  "cryptovol-data.js", "savings-data.js",
  "inventories-data.js", "muni-data.js", "highyield-data.js",
  "nfci-data.js", "phillips-data.js", "goldminers-data.js",
  "divgrowth-data.js", "gdpnow-data.js",
  "michigan-data.js", "sectorrates-data.js", "billshare-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-20 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const gd = load("gdpnow_summary.json"),
      mi = load("michigan_summary.json"),
      sr = load("sectorrates_summary.json"),
      bs = load("billshare_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición LXXXIV-LXXXVII con cifras",
  els["strip-gdpnow"].textContent.includes(fmt(gd.current.gdp_yoy_pct, 1)) &&
  els["strip-michigan"].textContent.includes(fmt(mi.current.expected_pct, 1)) &&
  els["strip-sectorrates"].textContent.includes(fmt(Math.abs(sr.current.beta_rel_10), 1)) &&
  els["strip-billshare"].textContent.includes(fmt(bs.current.share_pct, 1)));
check("intro PIB declara nowcast y error",
  els["gdp-intro"].innerHTML.includes(fmt(gd.current.nowcast_pct, 1)) &&
  els["gdp-intro"].innerHTML.includes("nowcast"));
check("intro Michigan declara sesgo y extrapola",
  els["mich-intro"].innerHTML.includes(fmt(mi.current.expected_pct, 1)) &&
  els["mich-intro"].innerHTML.includes("extrapola"));
check("intro XLF/XLK declara beta y curva",
  els["sr-intro"].innerHTML.includes(fmt(sr.current.y10_pct, 2)) &&
  els["sr-intro"].innerHTML.includes("beta"));
check("intro letras declara cuota y billones",
  els["bs-intro"].innerHTML.includes(fmt(bs.current.share_pct, 1)) &&
  els["bs-intro"].innerHTML.includes("billones"));

/* JS == Python: régimen PIB, bucket Michigan, beta XLF/XLK, cuota letras */
const W20 = sandbox.FA_WAVE20;
let gdOk = true;
for (const g of gd.scenario_grid) {
  const r = W20.gdpRow(g.growth_pct);
  if (Math.abs(r.spy_fwd4q_median_pct - g.spy_fwd4q_median_pct) > 0.001 ||
      r.regime !== g.regime) gdOk = false;
}
check("régimen PIB JS == Python (-2..5%)", gdOk);
let miOk = true;
for (const g of mi.scenario_grid) {
  const r = W20.michiganRow(g.expected_pct);
  if (Math.abs(r.realized_median_pct - g.realized_median_pct) > 0.001 ||
      r.bucket !== g.bucket) miOk = false;
}
check("bucket Michigan JS == Python (0..8%)", miOk);
let srOk = true;
for (const g of sr.scenario_grid) {
  const r = W20.sectorRatesRow(g.d10_pp);
  if (Math.abs(r.rel_implied_beta_pct - g.rel_implied_beta_pct) > 0.001 ||
      Math.abs(r.rel_implied_roll_pct - g.rel_implied_roll_pct) > 0.001)
    srOk = false;
}
check("beta XLF/XLK JS == Python (-1..1 pp)", srOk);
let bsOk = true;
for (const g of bs.scenario_grid) {
  const r = W20.billShareRow(g.share_pct);
  if (Math.abs(r.share_change4q_median_pp - g.share_change4q_median_pp) > 0.001 ||
      r.bucket !== g.bucket) bsOk = false;
}
check("cuota letras JS == Python (10..35%)", bsOk);

const gdS = sandbox.GDPNOW_DATA.series,
      miS = sandbox.MICHIGAN_DATA.series,
      srS = sandbox.SECTORRATES_DATA.series,
      bsS = sandbox.BILLSHARE_DATA.series;
check("series ola 20 alineadas",
  gdS.yoy.length === gdS.dates.length &&
  gdS.now.length === gdS.dates.length &&
  gdS.ind.length === gdS.dates.length &&
  miS.exp.length === miS.dates.length &&
  miS.cpi.length === miS.dates.length &&
  miS.real.length === miS.dates.length &&
  srS.xlf.length === srS.dates.length &&
  srS.xlk.length === srS.dates.length &&
  srS.spy.length === srS.dates.length &&
  bsS.share.length === bsS.dates.length &&
  bsS.fed.length === bsS.dates.length);

try {
  els["gdp-scenario"].value = "5";
  els["gdp-scenario"]._ev.input();
  check("slider PIB +5% reproduce rejilla Python",
    els["gdp-readout"].textContent.includes(
      gd.scenario_grid[gd.scenario_grid.length - 1].regime));
  els["gdp-scenario"].value = "2"; els["gdp-scenario"]._ev.input();
  els["mich-scenario"].value = "8";
  els["mich-scenario"]._ev.input();
  check("slider Michigan 8% reproduce bucket Python",
    els["mich-readout"].textContent.includes(
      mi.scenario_grid[mi.scenario_grid.length - 1].bucket));
  els["mich-scenario"].value = "5"; els["mich-scenario"]._ev.input();
  els["sr-scenario"].value = "1";
  els["sr-scenario"]._ev.input();
  check("slider 10a +1pp reproduce beta Python",
    els["sr-readout"].textContent.includes(
      fmt(Math.abs(sr.scenario_grid[sr.scenario_grid.length - 1]
        .rel_implied_beta_pct), 1)));
  els["sr-scenario"].value = "0.5"; els["sr-scenario"]._ev.input();
  els["bs-scenario"].value = "35";
  els["bs-scenario"]._ev.input();
  check("slider cuota 35% reproduce bucket Python",
    els["bs-readout"].textContent.includes(
      bs.scenario_grid[bs.scenario_grid.length - 1].bucket));
  els["bs-scenario"].value = "20"; els["bs-scenario"]._ev.input();
  els["gdp-show-ind"].checked = false;
  els["gdp-show-ind"]._ev.change();
  els["mich-show-real"].checked = false;
  els["mich-show-real"]._ev.change();
  els["sr-show-spy"].checked = false;
  els["sr-show-spy"]._ev.change();
  els["bs-show-fed"].checked = false;
  els["bs-show-fed"]._ev.change();
  els["gdp-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["mich-chart"]._ev.mousemove({ clientX: 450 });
  els["sr-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["bs-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 20 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones LXXXIV-LXXXVII + riesgos CLI (renumerado ola 33)",
  ["LXXXIV.", "LXXXV.", "LXXXVI.", "LXXXVII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 17 en CSS", css.includes("ola 20") && css.includes("polish 17"));
check("scripts defer ola 20",
  ["gdpnow-data.js", "michigan-data.js",
   "sectorrates-data.js", "billshare-data.js", "wave20.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 20: todo OK");
process.exit(failures ? 1 : 0);
