"use strict";
/* Validación web ola 18 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-17 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 18 JS == Python.
   Uso: node tests/validate_wave17.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-18 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const sav = load("savings_summary.json"),
      inv = load("inventories_summary.json"),
      mu = load("muni_summary.json"),
      hy = load("highyield_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición LXXIV-LXXVII con cifras",
  els["strip-savings"].textContent.includes(fmt(sav.current.rate_pct, 1)) &&
  els["strip-inventories"].textContent.includes(fmt(inv.current.isr, 2)) &&
  els["strip-muni"].textContent.includes(fmt(mu.current.breakeven_bracket_pct, 0)) &&
  els["strip-highyield"].textContent.includes(fmt(hy.current.hyg.cagr_pct, 1)));
check("intro ahorro declara base 2019 y excedente",
  els["sav-intro"].innerHTML.includes(fmt(sav.current.rate_2019_mean_pct, 1)) &&
  els["sav-intro"].innerHTML.includes("excedente"));
check("intro inventarios declara nivel vs cambio",
  els["inv-intro"].innerHTML.includes(fmt(inv.current.isr, 2)) &&
  els["inv-intro"].innerHTML.includes("recesión"));
check("intro municipales declara equilibrio y no-SEC",
  els["muni-intro"].innerHTML.includes(fmt(mu.current.breakeven_bracket_pct, 0)) &&
  els["muni-intro"].innerHTML.includes("no SEC"));
check("intro HY declara carry y beta",
  els["hyq-intro"].innerHTML.includes(fmt(hy.current.hyg.carry_ann_pct, 1)) &&
  els["hyq-intro"].innerHTML.includes("beta"));

/* JS == Python: buckets ahorro/inventarios, TEY, beta IEF */
const W18 = sandbox.FA_WAVE18;
let savOk = true;
for (const g of sav.scenario_grid) {
  const r = W18.savingsRow(g.rate_pct);
  if (Math.abs(r.excess_monthly_bn - g.excess_monthly_bn) > 0.001 ||
      r.bucket !== g.bucket) savOk = false;
}
check("bucket ahorro JS == Python (0..12%)", savOk);
let invOk = true;
for (const g of inv.scenario_grid) {
  const r = W18.inventoriesRow(g.isr_yoy_pct);
  if (Math.abs(r.ipman_fwd6_median_pct -
               g.ipman_fwd6_median_pct) > 0.001 ||
      r.bucket !== g.bucket) invOk = false;
}
check("bucket inventarios JS == Python (-6..10%)", invOk);
let muOk = true;
for (const g of mu.scenario_grid) {
  const r = W18.muniRow(g.bracket_pct);
  if (Math.abs(r.tey_pct - g.tey_pct) > 0.001 ||
      Math.abs(r.agg_after_tax_pct - g.agg_after_tax_pct) > 0.001)
    muOk = false;
}
check("TEY tramo supuesto JS == Python (0..40%)", muOk);
let hyOk = true;
for (const g of hy.scenario_grid) {
  const r = W18.highYieldRow(g.ief_move_pct);
  if (Math.abs(r.hyg_implied_pct - g.hyg_implied_pct) > 0.001 ||
      Math.abs(r.lqd_implied_pct - g.lqd_implied_pct) > 0.001)
    hyOk = false;
}
check("beta IEF JS == Python (-10..10%)", hyOk);

const savS = sandbox.SAVINGS_DATA.series,
      invS = sandbox.INVENTORIES_DATA.series,
      muS = sandbox.MUNI_DATA.series,
      hyS = sandbox.HIGHYIELD_DATA.series;
check("series ola 18 alineadas",
  savS.rate.length === savS.dates.length &&
  savS.rdpi_yoy.length === savS.dates.length &&
  invS.isr.length === invS.dates.length &&
  invS.retail.length === invS.dates.length &&
  invS.mfg.length === invS.dates.length &&
  muS.mub.length === muS.dates.length &&
  muS.agg.length === muS.dates.length &&
  hyS.hyg.length === hyS.dates.length &&
  hyS.lqd.length === hyS.dates.length &&
  hyS.ief.length === hyS.dates.length);

try {
  els["sav-scenario"].value = "12";
  els["sav-scenario"]._ev.input();
  check("slider ahorro 12% reproduce rejilla Python",
    els["sav-readout"].textContent.includes(
      sav.scenario_grid[sav.scenario_grid.length - 1].bucket));
  els["sav-scenario"].value = "4"; els["sav-scenario"]._ev.input();
  els["inv-scenario"].value = "10";
  els["inv-scenario"]._ev.input();
  check("slider ratio +10% reproduce bucket Python",
    els["inv-readout"].textContent.includes(
      inv.scenario_grid[inv.scenario_grid.length - 1].bucket));
  els["inv-scenario"].value = "-6"; els["inv-scenario"]._ev.input();
  els["muni-scenario"].value = "40";
  els["muni-scenario"]._ev.input();
  check("slider tramo 40% reproduce TEY Python",
    els["muni-readout"].textContent.includes(
      fmt(mu.scenario_grid[mu.scenario_grid.length - 1].tey_pct, 1)));
  els["muni-scenario"].value = "22"; els["muni-scenario"]._ev.input();
  els["hyq-scenario"].value = "10";
  els["hyq-scenario"]._ev.input();
  check("slider IEF +10% reproduce beta Python",
    els["hyq-readout"].textContent.includes(
      fmt(hy.scenario_grid[hy.scenario_grid.length - 1]
        .lqd_implied_pct, 1)));
  els["hyq-scenario"].value = "5"; els["hyq-scenario"]._ev.input();
  els["sav-show-rdpi"].checked = false;
  els["sav-show-rdpi"]._ev.change();
  els["inv-show-mfg"].checked = false;
  els["inv-show-mfg"]._ev.change();
  els["muni-show-agg"].checked = false;
  els["muni-show-agg"]._ev.change();
  els["hyq-show-ief"].checked = false;
  els["hyq-show-ief"]._ev.change();
  els["sav-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["inv-chart"]._ev.mousemove({ clientX: 450 });
  els["muni-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["hyq-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 18 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones LXXIV-LXXVII + riesgos CLI (renumerado ola 33)",
  ["LXXIV.", "LXXV.", "LXXVI.", "LXXVII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 15 en CSS", css.includes("ola 18") && css.includes("polish 15"));
check("scripts defer ola 18",
  ["savings-data.js", "inventories-data.js",
   "muni-data.js", "highyield-data.js", "wave18.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 18: todo OK");
process.exit(failures ? 1 : 0);
