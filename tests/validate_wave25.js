"use strict";
/* Validación web ola 25 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-24 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 25 JS == Python.
   Uso: node tests/validate_wave24.js  (exit != 0 si algo falla) */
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
  "retailpce-data.js", "bizconf-data.js", "utilities-data.js",
  "intlyield-data.js", "jolts-data.js",
  "breadth-data.js", "infra-data.js", "momqual-data.js",
  "capex-data.js", "ppi-data.js", "defense-data.js", "lowvol-data.js",
  "termstrade-data.js", "autosales-data.js", "semiconductors-data.js",
  "dgro-data.js", "construction-data.js", "ecommerce-data.js",
  "cybersecurity-data.js", "intlquality-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-25 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const cs = load("construction_summary.json"),
      ec = load("ecommerce_summary.json"),
      cy = load("cybersecurity_summary.json"),
      iq = load("intlquality_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CIX-CXII con cifras",
  els["strip-construction"].textContent.includes(fmt(Math.abs(cs.current.res_yoy_pct), 1)) &&
  els["strip-ecommerce"].textContent.includes(fmt(ec.current.share_pct, 1)) &&
  els["strip-cybersecurity"].textContent.includes(fmt(cy.current.cibr.cagr_pct, 1)) &&
  els["strip-intlquality"].textContent.includes(fmt(iq.current.iqlt.cagr_pct, 1)));
check("intro construcción declara nominal y XLII",
  els["cs-intro"].innerHTML.includes(fmt(Math.abs(cs.current.res_yoy_pct), 1)) &&
  els["cs-intro"].innerHTML.includes("XLII"));
check("intro e-commerce declara denominador y LXXXIX",
  els["ec-intro"].innerHTML.includes(fmt(ec.current.share_pct, 1)) &&
  els["ec-intro"].innerHTML.includes("LXXXIX"));
check("intro ciberseguridad declara mismo riesgo",
  els["cy-intro"].innerHTML.includes(fmt(cy.current.corr_cibr_hack, 2)) &&
  els["cy-intro"].innerHTML.includes("mismo riesgo"));
check("intro IQLT/VIGI declara distinto de VYMI XCII",
  els["iq-intro"].innerHTML.includes(fmt(iq.current.vigi_dist_growth_pct, 1)) &&
  els["iq-intro"].innerHTML.includes("XCII"));

/* JS == Python: bucket construcción, bucket e-commerce, mezclas */
const W25 = sandbox.FA_WAVE25;
let csOk = true;
for (const g of cs.scenario_grid) {
  const r = W25.constructionRow(g.res_yoy_pct);
  if (Math.abs(r.spy_fwd12_median_pct - g.spy_fwd12_median_pct) > 0.001 ||
      r.bucket !== g.bucket) csOk = false;
}
check("bucket construcción JS == Python (-20..20%)", csOk);
let ecOk = true;
for (const g of ec.scenario_grid) {
  const r = W25.ecommerceRow(g.pp_change);
  if (Math.abs(r.spy_fwd4_median_pct - g.spy_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) ecOk = false;
}
check("bucket e-commerce JS == Python (-1..3 pp)", ecOk);
let cyOk = true;
for (const g of cy.scenario_grid) {
  const r = W25.cyberRow(g.weight_cibr_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) cyOk = false;
}
check("mezcla CIBR/HACK JS == Python (0..100%)", cyOk);
let iqOk = true;
for (const g of iq.scenario_grid) {
  const r = W25.intlRow(g.weight_iqlt_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) iqOk = false;
}
check("mezcla IQLT/VIGI JS == Python (0..100%)", iqOk);

const csS = sandbox.CONSTRUCTION_DATA.series,
      ecS = sandbox.ECOMMERCE_DATA.series,
      cyS = sandbox.CYBERSECURITY_DATA.series,
      iqS = sandbox.INTLQUALITY_DATA.series;
check("series ola 25 alineadas",
  csS.total.length === csS.dates.length &&
  csS.res.length === csS.dates.length &&
  csS.nonres.length === csS.dates.length &&
  ecS.share.length === ecS.dates.length &&
  ecS.pp.length === ecS.dates.length &&
  cyS.cibr.length === cyS.dates.length &&
  cyS.hack.length === cyS.dates.length &&
  cyS.qqq.length === cyS.dates.length &&
  iqS.iqlt.length === iqS.dates.length &&
  iqS.vigi.length === iqS.dates.length &&
  iqS.vea.length === iqS.dates.length);

try {
  els["cs-scenario"].value = "20";
  els["cs-scenario"]._ev.input();
  check("slider construcción 20% reproduce rejilla Python",
    els["cs-readout"].textContent.includes(
      cs.scenario_grid[cs.scenario_grid.length - 1].bucket));
  els["cs-scenario"].value = "-5"; els["cs-scenario"]._ev.input();
  els["ec-scenario"].value = "3";
  els["ec-scenario"]._ev.input();
  check("slider e-commerce 3pp reproduce bucket Python",
    els["ec-readout"].textContent.includes(
      ec.scenario_grid[ec.scenario_grid.length - 1].bucket));
  els["ec-scenario"].value = "0.5"; els["ec-scenario"]._ev.input();
  els["cy-scenario"].value = "100";
  els["cy-scenario"]._ev.input();
  check("slider CIBR 100% reproduce mezcla Python",
    els["cy-readout"].textContent.includes(
      fmt(cy.scenario_grid[cy.scenario_grid.length - 1].cagr_pct, 1)));
  els["cy-scenario"].value = "50"; els["cy-scenario"]._ev.input();
  els["iq-scenario"].value = "100";
  els["iq-scenario"]._ev.input();
  check("slider IQLT 100% reproduce mezcla Python",
    els["iq-readout"].textContent.includes(
      fmt(iq.scenario_grid[iq.scenario_grid.length - 1].cagr_pct, 1)));
  els["iq-scenario"].value = "50"; els["iq-scenario"]._ev.input();
  els["cs-show-nonres"].checked = false;
  els["cs-show-nonres"]._ev.change();
  els["ec-show-pp"].checked = false;
  els["ec-show-pp"]._ev.change();
  els["cy-show-qqq"].checked = false;
  els["cy-show-qqq"]._ev.change();
  els["iq-show-vea"].checked = false;
  els["iq-show-vea"]._ev.change();
  els["cs-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["ec-chart"]._ev.mousemove({ clientX: 450 });
  els["cy-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["iq-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 25 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CIX-CXII + riesgos CLI (renumerado ola 33)",
  ["CIX.", "CX.", "CXI.", "CXII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 22 en CSS", css.includes("ola 25") && css.includes("polish 22"));
check("scripts defer ola 25",
  ["construction-data.js", "ecommerce-data.js",
   "cybersecurity-data.js", "intlquality-data.js", "wave25.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 25: todo OK");
process.exit(failures ? 1 : 0);
