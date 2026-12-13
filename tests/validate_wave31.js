"use strict";
/* Validación web ola 31 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-31 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 31 JS == Python.
   Uso: node tests/validate_wave31.js  (exit != 0 si algo falla) */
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
  "inventorygdp-data.js", "durables-data.js",
  "cloud-data.js", "emquality-data.js",
  "personalincome-data.js", "networth-data.js",
  "robotics-data.js", "smallquality-data.js",
  "corpmargin-data.js", "bizinvest-data.js",
  "genomics-data.js", "midcapquality-data.js",
  "govflows-data.js", "tradeopenness-data.js",
  "space-data.js", "largecapquality-data.js",
  "statelocaltax-data.js", "tradeprices-data.js",
  "cannabis-data.js", "value-data.js",
  "fedtax-data.js", "tradevolumes-data.js",
  "betting-data.js", "growth-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave31.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}




check("olas 1-31 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const sl = load("fedtax_summary.json"),
      px = load("tradevolumes_summary.json"),
      cn = load("betting_summary.json"),
      vt = load("growthlarge_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CXXXIX-CXLII con cifras",
  els["strip-fedtax"].textContent.includes(fmt(sl.current.tax_gdp_pct, 1)) &&
  els["strip-tradevolumes"].textContent.includes(fmt(px.current.imp_goods_yoy_pct, 1)) &&
  els["strip-betting"].textContent.includes(fmt(cn.current.betz.cagr_pct, 1)) &&
  els["strip-growthlarge"].textContent.includes(fmt(vt.current.vug.cagr_pct, 1)));
check("intro impuestos fed. declara composición y CXXIX/CXXXIV",
  els["ft-intro"].innerHTML.includes(fmt(sl.current.tax_gdp_pct, 1)) &&
  els["ft-intro"].innerHTML.includes("CXXIX") &&
  els["ft-intro"].innerHTML.includes("CXXXIV"));
check("intro volúmenes declara bienes/servicios y CXXX/CXXXV",
  els["tv-intro"].innerHTML.includes(fmt(px.current.imp_goods_yoy_pct, 1)) &&
  els["tv-intro"].innerHTML.includes("CXXX") &&
  els["tv-intro"].innerHTML.includes("CXXXV"));
check("intro apuestas declara corr y LCA/BJK",
  els["bt-intro"].innerHTML.includes(fmt(cn.current.corr_betz_pej, 2)) &&
  els["bt-intro"].innerHTML.includes("LCA/BJK"));
check("intro VUG/IVW declara IWF contraste XXIV",
  els["gg-intro"].innerHTML.includes(fmt(vt.current.iwf.cagr_pct, 1)) &&
  els["gg-intro"].innerHTML.includes("XXIV"));

/* JS == Python: bucket impuestos, bucket precios, mezclas */
const W30 = sandbox.FA_WAVE31;
let slOk = true;
for (const g of sl.scenario_grid) {
  const r = W30.fedTaxRow(g.tax_gdp_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) slOk = false;
}
check("bucket impuestos fed. JS == Python (8..14%)", slOk);
let pxOk = true;
for (const g of px.scenario_grid) {
  const r = W30.volumeRow(g.imp_goods_yoy_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) pxOk = false;
}
check("bucket volumen M bienes JS == Python (-10..12%)", pxOk);
let cnOk = true;
for (const g of cn.scenario_grid) {
  const r = W30.bettingRow(g.weight_betz_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) cnOk = false;
}
check("mezcla BETZ/PEJ JS == Python (0..100%)", cnOk);
let vtOk = true;
for (const g of vt.scenario_grid) {
  const r = W30.growthRow(g.weight_vug_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) vtOk = false;
}
check("mezcla VUG/IVW JS == Python (0..100%)", vtOk);

const slS = sandbox.FEDTAX_DATA.series,
      pxS = sandbox.TRADEVOLUMES_DATA.series,
      cnS = sandbox.BETTING_DATA.series,
      vtS = sandbox.GROWTHLARGE_DATA.series;
check("series ola 31 alineadas",
  slS.pers.length === slS.dates.length &&
  slS.corp.length === slS.dates.length &&
  slS.prod.length === slS.dates.length &&
  pxS.exp_goods.length === pxS.dates.length &&
  pxS.imp_goods.length === pxS.dates.length &&
  pxS.exp_services.length === pxS.dates.length &&
  pxS.imp_services.length === pxS.dates.length &&
  cnS.betz.length === cnS.dates.length &&
  cnS.pej.length === cnS.dates.length &&
  cnS.xly.length === cnS.dates.length &&
  vtS.vug.length === vtS.dates.length &&
  vtS.ivw.length === vtS.dates.length &&
  vtS.spy.length === vtS.dates.length);

try {
  els["ft-scenario"].value = "14";
  els["ft-scenario"]._ev.input();
  check("slider impuestos fed. 14% reproduce rejilla Python",
    els["ft-readout"].textContent.includes(
      sl.scenario_grid[sl.scenario_grid.length - 1].bucket));
  els["ft-scenario"].value = "11.5"; els["ft-scenario"]._ev.input();
  els["tv-scenario"].value = "12";
  els["tv-scenario"]._ev.input();
  check("slider volúmenes 12% reproduce bucket Python",
    els["tv-readout"].textContent.includes(
      px.scenario_grid[px.scenario_grid.length - 1].bucket));
  els["tv-scenario"].value = "8"; els["tv-scenario"]._ev.input();
  els["bt-scenario"].value = "100";
  els["bt-scenario"]._ev.input();
  check("slider BETZ 100% reproduce mezcla Python",
    els["bt-readout"].textContent.includes(
      fmt(cn.scenario_grid[cn.scenario_grid.length - 1].cagr_pct, 1)));
  els["bt-scenario"].value = "50"; els["bt-scenario"]._ev.input();
  els["gg-scenario"].value = "100";
  els["gg-scenario"]._ev.input();
  check("slider VUG 100% reproduce mezcla Python",
    els["gg-readout"].textContent.includes(
      fmt(vt.scenario_grid[vt.scenario_grid.length - 1].cagr_pct, 1)));
  els["gg-scenario"].value = "50"; els["gg-scenario"]._ev.input();
  els["ft-show-prod"].checked = false;
  els["ft-show-prod"]._ev.change();
  els["tv-show-impserv"].checked = false;
  els["tv-show-impserv"]._ev.change();
  els["bt-show-xly"].checked = false;
  els["bt-show-xly"]._ev.change();
  els["gg-show-spy"].checked = false;
  els["gg-show-spy"]._ev.change();
  els["ft-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["tv-chart"]._ev.mousemove({ clientX: 450 });
  els["bt-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["gg-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 31 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CXXXIX-CXLII + riesgos CLI (renumerado ola 33)",
  ["CXXXIX.", "CXL.", "CXLI.", "CXLII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 28 en CSS", css.includes("ola 31") && css.includes("polish 28"));
check("scripts defer ola 31",
  ["fedtax-data.js", "tradevolumes-data.js",
   "betting-data.js", "growth-data.js", "wave31.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 31: todo OK");
process.exit(failures ? 1 : 0);
