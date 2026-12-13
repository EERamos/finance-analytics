"use strict";
/* Validación web ola 27 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-26 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 27 JS == Python.
   Uso: node tests/validate_wave27.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}




check("olas 1-27 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pin = load("personalincome_summary.json"),
      nw = load("networth_summary.json"),
      rb = load("robotics_summary.json"),
      sq = load("smallquality_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CXIX-CXXII con cifras",
  els["strip-personalincome"].textContent.includes(fmt(pin.current.transfer_share_pct, 1)) &&
  els["strip-networth"].textContent.includes(fmt(nw.current.nw_dspi_pct, 0)) &&
  els["strip-robotics"].textContent.includes(fmt(rb.current.robo.cagr_pct, 1)) &&
  els["strip-smallquality"].textContent.includes(fmt(sq.current.dgrs.cagr_pct, 1)));
check("intro ingreso declara composición y LXXIV",
  els["pin-intro"].innerHTML.includes(fmt(pin.current.wage_share_pct, 1)) &&
  els["pin-intro"].innerHTML.includes("LXXIV"));
check("intro patrimonio declara stock y LIV",
  els["nw-intro"].innerHTML.includes(fmt(nw.current.nw_dspi_pct, 0)) &&
  els["nw-intro"].innerHTML.includes("LIV"));
check("intro robótica declara mismo riesgo y CXVI",
  els["rb-intro"].innerHTML.includes(fmt(rb.current.corr_robo_botz, 2)) &&
  els["rb-intro"].innerHTML.includes("CXVI"));
check("intro DGRS/XSHD declara distinto de XLVII y LXXXII",
  els["sq-intro"].innerHTML.includes(fmt(sq.current.xshd_dist_yield_pct, 1)) &&
  els["sq-intro"].innerHTML.includes("XLVII") &&
  els["sq-intro"].innerHTML.includes("LXXXII"));

/* JS == Python: bucket ingreso, bucket patrimonio, mezclas */
const W27 = sandbox.FA_WAVE27;
let pinOk = true;
for (const g of pin.scenario_grid) {
  const r = W27.incomeRow(g.transfer_share_pct);
  if (Math.abs(r.rdpi_fwd12_median_pct - g.rdpi_fwd12_median_pct) > 0.001 ||
      r.bucket !== g.bucket) pinOk = false;
}
check("bucket ingreso JS == Python (5..30%)", pinOk);
let nwOk = true;
for (const g of nw.scenario_grid) {
  const r = W27.wealthRow(g.wealth_yoy_pct);
  if (Math.abs(r.pce_fwd4_median_pct - g.pce_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) nwOk = false;
}
check("bucket patrimonio JS == Python (-15..20%)", nwOk);
let rbOk = true;
for (const g of rb.scenario_grid) {
  const r = W27.roboticsRow(g.weight_robo_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) rbOk = false;
}
check("mezcla ROBO/BOTZ JS == Python (0..100%)", rbOk);
let sqOk = true;
for (const g of sq.scenario_grid) {
  const r = W27.smallRow(g.weight_dgrs_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) sqOk = false;
}
check("mezcla DGRS/XSHD JS == Python (0..100%)", sqOk);

const pinS = sandbox.PERSONALINCOME_DATA.series,
      nwS = sandbox.NETWORTH_DATA.series,
      rbS = sandbox.ROBOTICS_DATA.series,
      sqS = sandbox.SMALLQUALITY_DATA.series;
check("series ola 27 alineadas",
  pinS.wage.length === pinS.dates.length &&
  pinS.transfer.length === pinS.dates.length &&
  pinS.tax.length === pinS.dates.length &&
  nwS.nw_dspi.length === nwS.dates.length &&
  nwS.nw_gdp.length === nwS.dates.length &&
  rbS.robo.length === rbS.dates.length &&
  rbS.botz.length === rbS.dates.length &&
  rbS.qqq.length === rbS.dates.length &&
  sqS.dgrs.length === sqS.dates.length &&
  sqS.xshd.length === sqS.dates.length &&
  sqS.iwm.length === sqS.dates.length);

try {
  els["pin-scenario"].value = "30";
  els["pin-scenario"]._ev.input();
  check("slider ingreso 30% reproduce rejilla Python",
    els["pin-readout"].textContent.includes(
      pin.scenario_grid[pin.scenario_grid.length - 1].bucket));
  els["pin-scenario"].value = "5"; els["pin-scenario"]._ev.input();
  check("slider ingreso 5% declara sin SPY antes de 1993",
    els["pin-readout"].textContent.includes("sin SPY"));
  els["pin-scenario"].value = "15"; els["pin-scenario"]._ev.input();
  els["nw-scenario"].value = "20";
  els["nw-scenario"]._ev.input();
  check("slider patrimonio 20% reproduce bucket Python",
    els["nw-readout"].textContent.includes(
      nw.scenario_grid[nw.scenario_grid.length - 1].bucket));
  els["nw-scenario"].value = "5"; els["nw-scenario"]._ev.input();
  els["rb-scenario"].value = "100";
  els["rb-scenario"]._ev.input();
  check("slider ROBO 100% reproduce mezcla Python",
    els["rb-readout"].textContent.includes(
      fmt(rb.scenario_grid[rb.scenario_grid.length - 1].cagr_pct, 1)));
  els["rb-scenario"].value = "50"; els["rb-scenario"]._ev.input();
  els["sq-scenario"].value = "100";
  els["sq-scenario"]._ev.input();
  check("slider DGRS 100% reproduce mezcla Python",
    els["sq-readout"].textContent.includes(
      fmt(sq.scenario_grid[sq.scenario_grid.length - 1].cagr_pct, 1)));
  els["sq-scenario"].value = "50"; els["sq-scenario"]._ev.input();
  els["pin-show-tax"].checked = false;
  els["pin-show-tax"]._ev.change();
  els["nw-show-gdp"].checked = false;
  els["nw-show-gdp"]._ev.change();
  els["rb-show-qqq"].checked = false;
  els["rb-show-qqq"]._ev.change();
  els["sq-show-iwm"].checked = false;
  els["sq-show-iwm"]._ev.change();
  els["pin-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["nw-chart"]._ev.mousemove({ clientX: 450 });
  els["rb-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["sq-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 27 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CXIX-CXXII + riesgos CLI (renumerado ola 33)",
  ["CXIX.", "CXX.", "CXXI.", "CXXII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 24 en CSS", css.includes("ola 27") && css.includes("polish 24"));
check("scripts defer ola 27",
  ["personalincome-data.js", "networth-data.js",
   "robotics-data.js", "smallquality-data.js", "wave27.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 27: todo OK");
process.exit(failures ? 1 : 0);
