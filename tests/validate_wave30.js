"use strict";
/* Validación web ola 30 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-30 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 30 JS == Python.
   Uso: node tests/validate_wave30.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}




check("olas 1-30 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const sl = load("statelocaltax_summary.json"),
      px = load("tradeprices_summary.json"),
      cn = load("cannabis_summary.json"),
      vt = load("valuelarge_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CXXXIV-CXXXVII con cifras",
  els["strip-statelocaltax"].textContent.includes(fmt(sl.current.tax_gdp_pct, 1)) &&
  els["strip-tradeprices"].textContent.includes(fmt(px.current.imp_goods_yoy_pct, 1)) &&
  els["strip-cannabis"].textContent.includes(fmt(cn.current.msos.cagr_pct, 1)) &&
  els["strip-valuelarge"].textContent.includes(fmt(vt.current.vtv.cagr_pct, 1)));
check("intro impuestos declara composición y CXXIX",
  els["sl-intro"].innerHTML.includes(fmt(sl.current.tax_gdp_pct, 1)) &&
  els["sl-intro"].innerHTML.includes("CXXIX"));
check("intro precios declara bienes/servicios y CXXX/CIV",
  els["px-intro"].innerHTML.includes(fmt(px.current.imp_goods_yoy_pct, 1)) &&
  els["px-intro"].innerHTML.includes("CXXX") &&
  els["px-intro"].innerHTML.includes("CIV"));
check("intro cannabis declara corr y MJ",
  els["cn-intro"].innerHTML.includes(fmt(cn.current.corr_msos_yolo, 2)) &&
  els["cn-intro"].innerHTML.includes("MJ"));
check("intro VTV/IVE declara IWD contraste XXIV",
  els["vv-intro"].innerHTML.includes(fmt(vt.current.iwd.cagr_pct, 1)) &&
  els["vv-intro"].innerHTML.includes("XXIV"));

/* JS == Python: bucket impuestos, bucket precios, mezclas */
const W30 = sandbox.FA_WAVE30;
let slOk = true;
for (const g of sl.scenario_grid) {
  const r = W30.taxRow(g.tax_gdp_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) slOk = false;
}
check("bucket impuestos E/L JS == Python (5,5..9,5%)", slOk);
let pxOk = true;
for (const g of px.scenario_grid) {
  const r = W30.priceRow(g.imp_goods_yoy_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) pxOk = false;
}
check("bucket precios M bienes JS == Python (-10..12%)", pxOk);
let cnOk = true;
for (const g of cn.scenario_grid) {
  const r = W30.cannabisRow(g.weight_msos_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) cnOk = false;
}
check("mezcla MSOS/YOLO JS == Python (0..100%)", cnOk);
let vtOk = true;
for (const g of vt.scenario_grid) {
  const r = W30.valueRow(g.weight_vtv_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) vtOk = false;
}
check("mezcla VTV/IVE JS == Python (0..100%)", vtOk);

const slS = sandbox.STATELOCALTAX_DATA.series,
      pxS = sandbox.TRADEPRICES_DATA.series,
      cnS = sandbox.CANNABIS_DATA.series,
      vtS = sandbox.VALUELARGE_DATA.series;
check("series ola 30 alineadas",
  slS.prop.length === slS.dates.length &&
  slS.sales.length === slS.dates.length &&
  slS.pers.length === slS.dates.length &&
  pxS.exp_goods.length === pxS.dates.length &&
  pxS.imp_goods.length === pxS.dates.length &&
  pxS.exp_services.length === pxS.dates.length &&
  pxS.imp_services.length === pxS.dates.length &&
  cnS.msos.length === cnS.dates.length &&
  cnS.yolo.length === cnS.dates.length &&
  cnS.mj.length === cnS.dates.length &&
  vtS.vtv.length === vtS.dates.length &&
  vtS.ive.length === vtS.dates.length &&
  vtS.spy.length === vtS.dates.length);

try {
  els["sl-scenario"].value = "9.5";
  els["sl-scenario"]._ev.input();
  check("slider impuestos 9,5% reproduce rejilla Python",
    els["sl-readout"].textContent.includes(
      sl.scenario_grid[sl.scenario_grid.length - 1].bucket));
  els["sl-scenario"].value = "8.5"; els["sl-scenario"]._ev.input();
  els["px-scenario"].value = "12";
  els["px-scenario"]._ev.input();
  check("slider precios 12% reproduce bucket Python",
    els["px-readout"].textContent.includes(
      px.scenario_grid[px.scenario_grid.length - 1].bucket));
  els["px-scenario"].value = "8"; els["px-scenario"]._ev.input();
  els["cn-scenario"].value = "100";
  els["cn-scenario"]._ev.input();
  check("slider MSOS 100% reproduce mezcla Python",
    els["cn-readout"].textContent.includes(
      fmt(cn.scenario_grid[cn.scenario_grid.length - 1].cagr_pct, 1)));
  els["cn-scenario"].value = "50"; els["cn-scenario"]._ev.input();
  els["vv-scenario"].value = "100";
  els["vv-scenario"]._ev.input();
  check("slider VTV 100% reproduce mezcla Python",
    els["vv-readout"].textContent.includes(
      fmt(vt.scenario_grid[vt.scenario_grid.length - 1].cagr_pct, 1)));
  els["vv-scenario"].value = "50"; els["vv-scenario"]._ev.input();
  els["sl-show-pers"].checked = false;
  els["sl-show-pers"]._ev.change();
  els["px-show-impserv"].checked = false;
  els["px-show-impserv"]._ev.change();
  els["cn-show-mj"].checked = false;
  els["cn-show-mj"]._ev.change();
  els["vv-show-spy"].checked = false;
  els["vv-show-spy"]._ev.change();
  els["sl-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["px-chart"]._ev.mousemove({ clientX: 450 });
  els["cn-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["vv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 30 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CXXXIV-CXXXVII + riesgos CLI (renumerado ola 33)",
  ["CXXXIV.", "CXXXV.", "CXXXVI.", "CXXXVII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 27 en CSS", css.includes("ola 30") && css.includes("polish 27"));
check("scripts defer ola 30",
  ["statelocaltax-data.js", "tradeprices-data.js",
   "cannabis-data.js", "value-data.js", "wave30.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 30: todo OK");
process.exit(failures ? 1 : 0);
