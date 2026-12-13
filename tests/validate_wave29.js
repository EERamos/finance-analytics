"use strict";
/* Validación web ola 29 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-29 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 29 JS == Python.
   Uso: node tests/validate_wave28.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}




check("olas 1-29 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const gv = load("govflows_summary.json"),
      op = load("tradeopenness_summary.json"),
      uf = load("space_summary.json"),
      lq = load("largecapquality_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CXXIX-CXXXII con cifras",
  els["strip-govflows"].textContent.includes(fmt(gv.current.fed_exp_share_pct, 1)) &&
  els["strip-tradeopenness"].textContent.includes(fmt(op.current.openness_pct, 1)) &&
  els["strip-space"].textContent.includes(fmt(uf.current.ufo.cagr_pct, 1)) &&
  els["strip-largecapquality"].textContent.includes(fmt(lq.current.qual.cagr_pct, 1)));
check("intro gobierno declara flujos brutos y LIX",
  els["gv-intro"].innerHTML.includes(fmt(gv.current.fed_exp_share_pct, 1)) &&
  els["gv-intro"].innerHTML.includes("LIX"));
check("intro apertura declara bruto y LX/CIV",
  els["op-intro"].innerHTML.includes(fmt(op.current.openness_pct, 1)) &&
  els["op-intro"].innerHTML.includes("LX") &&
  els["op-intro"].innerHTML.includes("CIV"));
check("intro espacio declara beta temático y CI",
  els["uf-intro"].innerHTML.includes(fmt(uf.current.corr_ufo_arkx, 2)) &&
  els["uf-intro"].innerHTML.includes("CI"));
check("intro QUAL/SPHQ declara MTUM contraste XCVII",
  els["lq-intro"].innerHTML.includes(fmt(lq.current.mtum.cagr_pct, 1)) &&
  els["lq-intro"].innerHTML.includes("XCVII"));

/* JS == Python: bucket gobierno, bucket apertura, mezclas */
const W29 = sandbox.FA_WAVE29;
let gvOk = true;
for (const g of gv.scenario_grid) {
  const r = W29.govRow(g.exp_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) gvOk = false;
}
check("bucket gasto federal JS == Python (16..29%)", gvOk);
let opOk = true;
for (const g of op.scenario_grid) {
  const r = W29.opennessRow(g.openness_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) opOk = false;
}
check("bucket apertura JS == Python (12..31%)", opOk);
let ufOk = true;
for (const g of uf.scenario_grid) {
  const r = W29.spaceRow(g.weight_ufo_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) ufOk = false;
}
check("mezcla UFO/ARKX JS == Python (0..100%)", ufOk);
let lqOk = true;
for (const g of lq.scenario_grid) {
  const r = W29.qualityRow(g.weight_qual_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) lqOk = false;
}
check("mezcla QUAL/SPHQ JS == Python (0..100%)", lqOk);

const gvS = sandbox.GOVFLOWS_DATA.series,
      opS = sandbox.TRADEOPENNESS_DATA.series,
      ufS = sandbox.SPACE_DATA.series,
      lqS = sandbox.LARGECAPQUALITY_DATA.series;
check("series ola 29 alineadas",
  gvS.fed_rec.length === gvS.dates.length &&
  gvS.fed_exp.length === gvS.dates.length &&
  gvS.sl_exp.length === gvS.dates.length &&
  opS.exports.length === opS.dates.length &&
  opS.imports.length === opS.dates.length &&
  opS.openness.length === opS.dates.length &&
  ufS.ufo.length === ufS.dates.length &&
  ufS.arkx.length === ufS.dates.length &&
  ufS.rokt.length === ufS.dates.length &&
  lqS.qual.length === lqS.dates.length &&
  lqS.sphq.length === lqS.dates.length &&
  lqS.spy.length === lqS.dates.length);

try {
  els["gv-scenario"].value = "29";
  els["gv-scenario"]._ev.input();
  check("slider gasto federal 29% reproduce rejilla Python",
    els["gv-readout"].textContent.includes(
      gv.scenario_grid[gv.scenario_grid.length - 1].bucket));
  els["gv-scenario"].value = "22"; els["gv-scenario"]._ev.input();
  els["op-scenario"].value = "31";
  els["op-scenario"]._ev.input();
  check("slider apertura 31% reproduce bucket Python",
    els["op-readout"].textContent.includes(
      op.scenario_grid[op.scenario_grid.length - 1].bucket));
  els["op-scenario"].value = "24"; els["op-scenario"]._ev.input();
  els["uf-scenario"].value = "100";
  els["uf-scenario"]._ev.input();
  check("slider UFO 100% reproduce mezcla Python",
    els["uf-readout"].textContent.includes(
      fmt(uf.scenario_grid[uf.scenario_grid.length - 1].cagr_pct, 1)));
  els["uf-scenario"].value = "50"; els["uf-scenario"]._ev.input();
  els["lq-scenario"].value = "100";
  els["lq-scenario"]._ev.input();
  check("slider QUAL 100% reproduce mezcla Python",
    els["lq-readout"].textContent.includes(
      fmt(lq.scenario_grid[lq.scenario_grid.length - 1].cagr_pct, 1)));
  els["lq-scenario"].value = "50"; els["lq-scenario"]._ev.input();
  els["gv-show-slexp"].checked = false;
  els["gv-show-slexp"]._ev.change();
  els["op-show-open"].checked = false;
  els["op-show-open"]._ev.change();
  els["uf-show-rokt"].checked = false;
  els["uf-show-rokt"]._ev.change();
  els["lq-show-spy"].checked = false;
  els["lq-show-spy"]._ev.change();
  els["gv-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["op-chart"]._ev.mousemove({ clientX: 450 });
  els["uf-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["lq-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 29 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CXXIX-CXXXII + riesgos CLI (renumerado ola 33)",
  ["CXXIX.", "CXXX.", "CXXXI.", "CXXXII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 26 en CSS", css.includes("ola 29") && css.includes("polish 26"));
check("scripts defer ola 29",
  ["govflows-data.js", "tradeopenness-data.js",
   "space-data.js", "largecapquality-data.js", "wave29.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 29: todo OK");
process.exit(failures ? 1 : 0);
