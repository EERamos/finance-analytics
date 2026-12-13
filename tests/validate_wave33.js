"use strict";
/* Validación web ola 33 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-33 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 33 JS == Python.
   Uso: node tests/validate_wave33.js  (exit != 0 si algo falla) */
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
  "fedexp-data.js", "netexports-data.js",
  "gaming-data.js", "totalmarket-data.js",
  "stateexp-data.js", "domestic-data.js",
  "quantum-data.js", "extendedmarket-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}




check("olas 1-33 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const sx = load("stateexp_summary.json"),
      dc = load("domestic_summary.json"),
      qt = load("quantum_summary.json"),
      xm = load("extendedmarket_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CXLVII-CL con cifras",
  els["strip-stateexp"].textContent.includes(fmt(sx.current.benefits_share_pct, 1)) &&
  els["strip-domestic"].textContent.includes(fmt(dc.current.domestic_pp, 1)) &&
  els["strip-quantum"].textContent.includes(fmt(qt.current.qtum.cagr_pct, 1)) &&
  els["strip-extended"].textContent.includes(fmt(xm.current.vxf.cagr_pct, 1)));
check("intro gasto E/L declara función y CXXIX/CXXXIV/CXLIII",
  els["sx-intro"].innerHTML.includes(fmt(sx.current.total_gdp_pct, 1)) &&
  els["sx-intro"].innerHTML.includes("CXXIX") &&
  els["sx-intro"].innerHTML.includes("CXXXIV") &&
  els["sx-intro"].innerHTML.includes("CXLIII"));
check("intro doméstico declara pp y CXLIV",
  els["dc-intro"].innerHTML.includes(fmt(dc.current.gdp_pct, 1)) &&
  els["dc-intro"].innerHTML.includes("CXLIV"));
check("intro QTUM declara corr, comisiones y WQTM",
  els["qt-intro"].innerHTML.includes(fmt(qt.current.corr_qtum_qqq, 2)) &&
  els["qt-intro"].innerHTML.includes("Comisiones") &&
  els["qt-intro"].innerHTML.includes("WQTM"));
check("intro VXF/SPTM declara comisiones y CXLVI",
  els["xm-intro"].innerHTML.includes(fmt(xm.current.sptm.cagr_pct, 1)) &&
  els["xm-intro"].innerHTML.includes("0,05") &&
  els["xm-intro"].innerHTML.includes("CXLVI"));

/* JS == Python: bucket beneficios, bucket doméstico, mezclas */
const W33 = sandbox.FA_WAVE33;
let sxOk = true;
for (const g of sx.scenario_grid) {
  const r = W33.stateExpRow(g.benefits_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) sxOk = false;
}
check("bucket beneficios gasto E/L JS == Python (15..32%)", sxOk);
let dcOk = true;
for (const g of dc.scenario_grid) {
  const r = W33.domesticRow(g.domestic_pp);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) dcOk = false;
}
check("bucket doméstico JS == Python (-2..6 pp)", dcOk);
let qtOk = true;
for (const g of qt.scenario_grid) {
  const r = W33.quantumRow(g.weight_qtum_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) qtOk = false;
}
check("mezcla QTUM/QQQ JS == Python (0..100%)", qtOk);
let xmOk = true;
for (const g of xm.scenario_grid) {
  const r = W33.extendedRow(g.weight_vxf_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) xmOk = false;
}
check("mezcla VXF/SPTM JS == Python (0..100%)", xmOk);

const sxS = sandbox.STATEEXP_DATA.series,
      dcS = sandbox.DOMESTIC_DATA.series,
      qtS = sandbox.QUANTUM_DATA.series,
      xmS = sandbox.EXTENDEDMARKET_DATA.series;
check("series ola 33 alineadas",
  sxS.consumption.length === sxS.dates.length &&
  sxS.benefits.length === sxS.dates.length &&
  sxS.medicaid.length === sxS.dates.length &&
  sxS.interest.length === sxS.dates.length &&
  dcS.pce.length === dcS.dates.length &&
  dcS.inv.length === dcS.dates.length &&
  dcS.gov.length === dcS.dates.length &&
  dcS.domestic.length === dcS.dates.length &&
  qtS.qtum.length === qtS.dates.length &&
  qtS.qqq.length === qtS.dates.length &&
  qtS.soxx.length === qtS.dates.length &&
  xmS.vxf.length === xmS.dates.length &&
  xmS.sptm.length === xmS.dates.length &&
  xmS.spy.length === xmS.dates.length);

try {
  els["sx-scenario"].value = "32";
  els["sx-scenario"]._ev.input();
  check("slider beneficios 32% reproduce rejilla Python",
    els["sx-readout"].textContent.includes(
      sx.scenario_grid[sx.scenario_grid.length - 1].bucket));
  els["sx-scenario"].value = "28"; els["sx-scenario"]._ev.input();
  els["dc-scenario"].value = "6";
  els["dc-scenario"]._ev.input();
  check("slider doméstico 6 pp reproduce bucket Python",
    els["dc-readout"].textContent.includes(
      dc.scenario_grid[dc.scenario_grid.length - 1].bucket));
  els["dc-scenario"].value = "2.75"; els["dc-scenario"]._ev.input();
  els["qt-scenario"].value = "100";
  els["qt-scenario"]._ev.input();
  check("slider QTUM 100% reproduce mezcla Python",
    els["qt-readout"].textContent.includes(
      fmt(qt.scenario_grid[qt.scenario_grid.length - 1].cagr_pct, 1)));
  els["qt-scenario"].value = "50"; els["qt-scenario"]._ev.input();
  els["xm-scenario"].value = "100";
  els["xm-scenario"]._ev.input();
  check("slider VXF 100% reproduce mezcla Python",
    els["xm-readout"].textContent.includes(
      fmt(xm.scenario_grid[xm.scenario_grid.length - 1].cagr_pct, 1)));
  els["xm-scenario"].value = "50"; els["xm-scenario"]._ev.input();
  els["sx-show-interest"].checked = false;
  els["sx-show-interest"]._ev.change();
  els["dc-show-gov"].checked = false;
  els["dc-show-gov"]._ev.change();
  els["qt-show-soxx"].checked = false;
  els["qt-show-soxx"]._ev.change();
  els["xm-show-spy"].checked = false;
  els["xm-show-spy"]._ev.change();
  els["sx-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["dc-chart"]._ev.mousemove({ clientX: 450 });
  els["qt-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["xm-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 33 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CXLVII-CL + riesgos CLI",
  ["CXLVII.", "CXLVIII.", "CXLIX.", "CL.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 30 en CSS", css.includes("ola 33") && css.includes("polish 30"));
check("scripts defer ola 33",
  ["fedexp-data.js", "netexports-data.js",
   "gaming-data.js", "totalmarket-data.js",
  "stateexp-data.js", "domestic-data.js",
  "quantum-data.js", "extendedmarket-data.js", "wave32.js", "wave33.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 33: todo OK");
process.exit(failures ? 1 : 0);
