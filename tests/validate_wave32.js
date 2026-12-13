"use strict";
/* Validación web ola 32 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-32 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 32 JS == Python.
   Uso: node tests/validate_wave32.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave31.js", "wave32.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}




check("olas 1-32 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const sl = load("fedexp_summary.json"),
      px = load("netexports_summary.json"),
      cn = load("gaming_summary.json"),
      vt = load("totalmarket_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CXLIII-CXLVI con cifras",
  els["strip-fedexp"].textContent.includes(fmt(sl.current.interest_share_pct, 1)) &&
  els["strip-netexports"].textContent.includes(fmt(Math.abs(px.current.net_pp), 1)) &&
  els["strip-gaming"].textContent.includes(fmt(cn.current.nerd.cagr_pct, 1)) &&
  els["strip-totalmarket"].textContent.includes(fmt(vt.current.vti.cagr_pct, 1)));
check("intro gasto fed. declara función y CXXIX/CXXXIX",
  els["fe-intro"].innerHTML.includes(fmt(sl.current.total_gdp_pct, 1)) &&
  els["fe-intro"].innerHTML.includes("CXXIX") &&
  els["fe-intro"].innerHTML.includes("CXXXIX"));
check("intro netas declara pp y CXXX/CXXXV/CXL",
  els["nx-intro"].innerHTML.includes(fmt(px.current.gdp_pct, 1)) &&
  els["nx-intro"].innerHTML.includes("CXXX") &&
  els["nx-intro"].innerHTML.includes("CXL"));
check("intro esports declara corr y comisiones",
  els["gm-intro"].innerHTML.includes(fmt(cn.current.corr_nerd_hero, 2)) &&
  els["gm-intro"].innerHTML.includes("Comisiones"));
check("intro VTI/ITOT declara comisiones 0,03",
  els["tm-intro"].innerHTML.includes(fmt(vt.current.itot.cagr_pct, 1)) &&
  els["tm-intro"].innerHTML.includes("0,03"));

/* JS == Python: bucket intereses, bucket netas, mezclas */
const W30 = sandbox.FA_WAVE32;
let slOk = true;
for (const g of sl.scenario_grid) {
  const r = W30.fedExpRow(g.interest_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) slOk = false;
}
check("bucket intereses gasto JS == Python (5..20%)", slOk);
let pxOk = true;
for (const g of px.scenario_grid) {
  const r = W30.netExpRow(g.net_pp);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) pxOk = false;
}
check("bucket netas JS == Python (-2..2 pp)", pxOk);
let cnOk = true;
for (const g of cn.scenario_grid) {
  const r = W30.gamingRow(g.weight_nerd_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) cnOk = false;
}
check("mezcla NERD/HERO JS == Python (0..100%)", cnOk);
let vtOk = true;
for (const g of vt.scenario_grid) {
  const r = W30.totalRow(g.weight_vti_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) vtOk = false;
}
check("mezcla VTI/ITOT JS == Python (0..100%)", vtOk);

const slS = sandbox.FEDEXP_DATA.series,
      pxS = sandbox.NETEXPORTS_DATA.series,
      cnS = sandbox.GAMING_DATA.series,
      vtS = sandbox.TOTALMARKET_DATA.series;
check("series ola 32 alineadas",
  slS.defense.length === slS.dates.length &&
  slS.social.length === slS.dates.length &&
  slS.health.length === slS.dates.length &&
  slS.interest.length === slS.dates.length &&
  pxS.net.length === pxS.dates.length &&
  pxS.exp.length === pxS.dates.length &&
  pxS.imp.length === pxS.dates.length &&
  cnS.nerd.length === cnS.dates.length &&
  cnS.hero.length === cnS.dates.length &&
  cnS.espo.length === cnS.dates.length &&
  vtS.vti.length === vtS.dates.length &&
  vtS.itot.length === vtS.dates.length &&
  vtS.spy.length === vtS.dates.length);

try {
  els["fe-scenario"].value = "20";
  els["fe-scenario"]._ev.input();
  check("slider intereses 20% reproduce rejilla Python",
    els["fe-readout"].textContent.includes(
      sl.scenario_grid[sl.scenario_grid.length - 1].bucket));
  els["fe-scenario"].value = "14"; els["fe-scenario"]._ev.input();
  els["nx-scenario"].value = "2";
  els["nx-scenario"]._ev.input();
  check("slider netas 2 pp reproduce bucket Python",
    els["nx-readout"].textContent.includes(
      px.scenario_grid[px.scenario_grid.length - 1].bucket));
  els["nx-scenario"].value = "0"; els["nx-scenario"]._ev.input();
  els["gm-scenario"].value = "100";
  els["gm-scenario"]._ev.input();
  check("slider NERD 100% reproduce mezcla Python",
    els["gm-readout"].textContent.includes(
      fmt(cn.scenario_grid[cn.scenario_grid.length - 1].cagr_pct, 1)));
  els["gm-scenario"].value = "50"; els["gm-scenario"]._ev.input();
  els["tm-scenario"].value = "100";
  els["tm-scenario"]._ev.input();
  check("slider VTI 100% reproduce mezcla Python",
    els["tm-readout"].textContent.includes(
      fmt(vt.scenario_grid[vt.scenario_grid.length - 1].cagr_pct, 1)));
  els["tm-scenario"].value = "50"; els["tm-scenario"]._ev.input();
  els["fe-show-interest"].checked = false;
  els["fe-show-interest"]._ev.change();
  els["nx-show-imp"].checked = false;
  els["nx-show-imp"]._ev.change();
  els["gm-show-espo"].checked = false;
  els["gm-show-espo"]._ev.change();
  els["tm-show-spy"].checked = false;
  els["tm-show-spy"]._ev.change();
  els["fe-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["nx-chart"]._ev.mousemove({ clientX: 450 });
  els["gm-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["tm-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 32 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CXLIII-CXLVI + riesgos CLI",
  ["CXLIII.", "CXLIV.", "CXLV.", "CXLVI.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 29 en CSS", css.includes("ola 32") && css.includes("polish 29"));
check("scripts defer ola 32",
  ["fedtax-data.js", "tradevolumes-data.js",
   "betting-data.js", "growth-data.js",
  "fedexp-data.js", "netexports-data.js",
  "gaming-data.js", "totalmarket-data.js", "wave31.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 32: todo OK");
process.exit(failures ? 1 : 0);
