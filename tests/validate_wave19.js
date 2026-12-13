"use strict";
/* Validación web ola 19 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-18 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 19 JS == Python.
   Uso: node tests/validate_wave19.js  (exit != 0 si algo falla) */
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
  "divgrowth-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-19 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const nf = load("nfci_summary.json"),
      ph = load("phillips_summary.json"),
      gm = load("goldminers_summary.json"),
      dg = load("divgrowth_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición LXXIX-LXXXII con cifras",
  els["strip-nfci"].textContent.includes(fmt(nf.current.nfci, 2)) &&
  els["strip-phillips"].textContent.includes(fmt(ph.current.unrate_pct, 1)) &&
  els["strip-goldminers"].textContent.includes(fmt(gm.current.beta_gld, 1)) &&
  els["strip-divgrowth"].textContent.includes(fmt(dg.current.schd.cagr_pct, 1)));
check("intro NFCI declara flojo y recesión",
  els["nfci-intro"].innerHTML.includes(fmt(nf.current.nfci, 2)) &&
  els["nfci-intro"].innerHTML.includes("recesión"));
check("intro Phillips declara pendiente y ruptura AHE",
  els["phi-intro"].innerHTML.includes(fmt(ph.current.eci_yoy_pct, 1)) &&
  els["phi-intro"].innerHTML.includes("rompió"));
check("intro GDX declara beta y decaimiento",
  els["gdx-intro"].innerHTML.includes(fmt(gm.current.beta_gld, 1)) &&
  els["gdx-intro"].innerHTML.includes("decae"));
check("intro SCHD declara beta rodante mínimo",
  els["schd-intro"].innerHTML.includes(fmt(dg.current.beta_roll36, 2)) &&
  els["schd-intro"].innerHTML.includes("mínimo"));

/* JS == Python: buckets NFCI, regresión Phillips, beta GDX, mezcla SCHD */
const W19 = sandbox.FA_WAVE19;
let nfOk = true;
for (const g of nf.scenario_grid) {
  const r = W19.nfciRow(g.nfci);
  if (Math.abs(r.spy_fwd12_median_pct - g.spy_fwd12_median_pct) > 0.001 ||
      r.bucket !== g.bucket) nfOk = false;
}
check("bucket NFCI JS == Python (-1..2)", nfOk);
let phOk = true;
for (const g of ph.scenario_grid) {
  const r = W19.phillipsRow(g.unrate_pct);
  if (Math.abs(r.eci_predicted_pct - g.eci_predicted_pct) > 0.001 ||
      r.regime !== g.regime) phOk = false;
}
check("Phillips JS == Python (paro 3..8%)", phOk);
let gmOk = true;
for (const g of gm.scenario_grid) {
  const r = W19.goldMinersRow(g.gold_move_pct);
  if (Math.abs(r.gdx_implied_beta_pct - g.gdx_implied_beta_pct) > 0.001 ||
      Math.abs(r.gdx_implied_roll_pct - g.gdx_implied_roll_pct) > 0.001)
    gmOk = false;
}
check("beta GDX JS == Python (-20..20%)", gmOk);
let dgOk = true;
for (const g of dg.scenario_grid) {
  const r = W19.divGrowthRow(g.weight_schd_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.max_dd_monthly_pct - g.max_dd_monthly_pct) > 0.001)
    dgOk = false;
}
check("mezcla SCHD JS == Python (0..100%)", dgOk);

const nfS = sandbox.NFCI_DATA.series,
      phS = sandbox.PHILLIPS_DATA.series,
      gmS = sandbox.GOLDMINERS_DATA.series,
      dgS = sandbox.DIVGROWTH_DATA.series;
check("series ola 19 alineadas",
  nfS.nfci.length === nfS.dates.length &&
  nfS.anfci.length === nfS.dates.length &&
  phS.unr.length === phS.dates.length &&
  phS.ahe.length === phS.dates.length &&
  phS.eci.length === phS.dates.length &&
  gmS.gdx.length === gmS.dates.length &&
  gmS.gld.length === gmS.dates.length &&
  gmS.spy.length === gmS.dates.length &&
  dgS.schd.length === dgS.dates.length &&
  dgS.spy.length === dgS.dates.length &&
  dgS.vig.length === dgS.dates.length);

try {
  els["nfci-scenario"].value = "2";
  els["nfci-scenario"]._ev.input();
  check("slider NFCI 2 reproduce rejilla Python",
    els["nfci-readout"].textContent.includes(
      nf.scenario_grid[nf.scenario_grid.length - 1].bucket));
  els["nfci-scenario"].value = "-0.5"; els["nfci-scenario"]._ev.input();
  els["phi-scenario"].value = "8";
  els["phi-scenario"]._ev.input();
  check("slider paro 8% reproduce régimen Python",
    els["phi-readout"].textContent.includes(
      ph.scenario_grid[ph.scenario_grid.length - 1].regime));
  els["phi-scenario"].value = "4"; els["phi-scenario"]._ev.input();
  els["gdx-scenario"].value = "20";
  els["gdx-scenario"]._ev.input();
  check("slider oro +20% reproduce beta Python",
    els["gdx-readout"].textContent.includes(
      fmt(gm.scenario_grid[gm.scenario_grid.length - 1]
        .gdx_implied_beta_pct, 1)));
  els["gdx-scenario"].value = "10"; els["gdx-scenario"]._ev.input();
  els["schd-scenario"].value = "100";
  els["schd-scenario"]._ev.input();
  check("slider SCHD 100% reproduce mezcla Python",
    els["schd-readout"].textContent.includes(
      fmt(dg.scenario_grid[dg.scenario_grid.length - 1].cagr_pct, 1)));
  els["schd-scenario"].value = "50"; els["schd-scenario"]._ev.input();
  els["nfci-show-anfci"].checked = false;
  els["nfci-show-anfci"]._ev.change();
  els["phi-show-eci"].checked = false;
  els["phi-show-eci"]._ev.change();
  els["gdx-show-spy"].checked = false;
  els["gdx-show-spy"]._ev.change();
  els["schd-show-vig"].checked = false;
  els["schd-show-vig"]._ev.change();
  els["nfci-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["phi-chart"]._ev.mousemove({ clientX: 450 });
  els["gdx-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["schd-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 19 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones LXXIX-LXXXII + riesgos CLI (renumerado ola 33)",
  ["LXXIX.", "LXXX.", "LXXXI.", "LXXXII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 16 en CSS", css.includes("ola 19") && css.includes("polish 16"));
check("scripts defer ola 19",
  ["nfci-data.js", "phillips-data.js",
   "goldminers-data.js", "divgrowth-data.js", "wave19.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 19: todo OK");
process.exit(failures ? 1 : 0);
