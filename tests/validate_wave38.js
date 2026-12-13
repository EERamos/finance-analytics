"use strict";
/* Validación web ola 38 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-38 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 38 JS == Python.
   Uso: node tests/validate_wave36.js  (exit != 0 si algo falla) */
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
  "pcecomp-data.js", "invfixed-data.js",
  "blockchain-data.js", "smallcap-data.js",
  "pceserv-data.js", "residnonres-data.js",
  "fintech-data.js", "midcap-data.js",
  "pcegoods-data.js", "equipip-data.js",
  "insurance-data.js", "largecap-data.js",
  "pcefood-data.js", "ipdetail-data.js",
  "capmarkets-data.js", "highdiv-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave36.js", "wave38.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






check("olas 1-38 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pr = load("pcefood_summary.json"),
      es = load("ipdetail_summary.json"),
      rb = load("capmarkets_summary.json"),
      dv = load("highdiv_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CLXVII-CLXX con cifras",
  els["strip-pcefood"].textContent.includes(fmt(pr.current.fserv_food_pct, 1)) &&
  els["strip-ipdetail"].textContent.includes(fmt(es.current.rd_iptot_pct, 1)) &&
  els["strip-capmarkets"].textContent.includes(fmt(rb.current.kce.cagr_pct, 1)) &&
  els["strip-highdiv"].textContent.includes(fmt(dv.current.sphd.cagr_pct, 1)));
check("intro comida declara CLIX/CLXIII y alojamiento",
  els["pfd-intro"].innerHTML.includes(fmt(pr.current.fhome_pce_pct, 1)) &&
  els["pfd-intro"].innerHTML.includes("CLIX") &&
  els["pfd-intro"].innerHTML.includes("alojamiento"));
check("intro IP declara CLX",
  els["ipd-intro"].innerHTML.includes(fmt(es.current.soft_iptot_pct, 1)) &&
  els["ipd-intro"].innerHTML.includes("CLX"));
check("intro KCE declara corr, comisiones y CLXV",
  els["cap-intro"].innerHTML.includes(fmt(rb.current.corr_kce_iai, 2)) &&
  els["cap-intro"].innerHTML.includes("Comisiones") &&
  els["cap-intro"].innerHTML.includes("CLXV"));
check("intro SPHD/HDV declara comisiones y pivote PFF/SPLV",
  els["sph-intro"].innerHTML.includes(fmt(dv.current.hdv.cagr_pct, 1)) &&
  els["sph-intro"].innerHTML.includes("0,30") &&
  els["sph-intro"].innerHTML.includes("PFF"));

/* JS == Python: bucket recreación, bucket comercial, mezclas */
const W38 = sandbox.FA_WAVE38;
let prOk = true;
for (const g of pr.scenario_grid) {
  const r = W38.pceFoodRow(g.fserv_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) prOk = false;
}
check("bucket comida JS == Python (30..60%)", prOk);
let esOk = true;
for (const g of es.scenario_grid) {
  const r = W38.ipDetailRow(g.rd_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) esOk = false;
}
check("bucket I+D JS == Python (30..70%)", esOk);
let rbOk = true;
for (const g of rb.scenario_grid) {
  const r = W38.capMarketsRow(g.weight_kce_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) rbOk = false;
}
check("mezcla KCE/IAI JS == Python (0..100%)", rbOk);
let dvOk = true;
for (const g of dv.scenario_grid) {
  const r = W38.highDivRow(g.weight_sphd_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) dvOk = false;
}
check("mezcla SPHD/HDV JS == Python (0..100%)", dvOk);

const prS = sandbox.PCEFOOD_DATA.series,
      esS = sandbox.IPDETAIL_DATA.series,
      rbS = sandbox.CAPMARKETS_DATA.series,
      dvS = sandbox.HIGHDIV_DATA.series;
check("series ola 38 alineadas",
  prS.fserv.length === prS.dates.length &&
  prS.fhome.length === prS.dates.length &&
  prS.food.length === prS.dates.length &&
  esS.soft.length === esS.dates.length &&
  esS.rd.length === esS.dates.length &&
  esS.orig.length === esS.dates.length &&
  rbS.kce.length === rbS.dates.length &&
  rbS.iai.length === rbS.dates.length &&
  rbS.spy.length === rbS.dates.length &&
  dvS.sphd.length === dvS.dates.length &&
  dvS.hdv.length === dvS.dates.length &&
  dvS.spy.length === dvS.dates.length);

try {
  els["pfd-scenario"].value = "60";
  els["pfd-scenario"]._ev.input();
  check("slider comida 60% sin trimestres reproduce rejilla Python",
    els["pfd-readout"].textContent.includes(
      pr.scenario_grid[pr.scenario_grid.length - 1].bucket));
  els["ipd-scenario"].value = "70";
  els["ipd-scenario"]._ev.input();
  check("slider I+D 70% reproduce bucket Python",
    els["ipd-readout"].textContent.includes(
      es.scenario_grid[es.scenario_grid.length - 1].bucket));
  els["ipd-scenario"].value = "55"; els["ipd-scenario"]._ev.input();
  els["cap-scenario"].value = "100";
  els["cap-scenario"]._ev.input();
  check("slider KCE 100% reproduce mezcla Python",
    els["cap-readout"].textContent.includes(
      fmt(rb.scenario_grid[rb.scenario_grid.length - 1].cagr_pct, 1)));
  els["cap-scenario"].value = "50"; els["cap-scenario"]._ev.input();
  els["sph-scenario"].value = "100";
  els["sph-scenario"]._ev.input();
  check("slider SPHD 100% reproduce mezcla Python",
    els["sph-readout"].textContent.includes(
      fmt(dv.scenario_grid[dv.scenario_grid.length - 1].cagr_pct, 1)));
  els["sph-scenario"].value = "50"; els["sph-scenario"]._ev.input();
  els["pfd-show-fserv"].checked = false;
  els["pfd-show-fserv"]._ev.change();
  els["ipd-show-orig"].checked = false;
  els["ipd-show-orig"]._ev.change();
  els["cap-show-spy"].checked = false;
  els["cap-show-spy"]._ev.change();
  els["sph-show-spy"].checked = false;
  els["sph-show-spy"]._ev.change();
  els["pfd-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["ipd-chart"]._ev.mousemove({ clientX: 450 });
  els["cap-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["sph-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 38 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLXVII-CLXX + riesgos CLXXI",
  ["CLXVII.", "CLXVIII.", "CLXIX.", "CLXX.", "CLXXI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 35 en CSS", css.includes("ola 38") && css.includes("polish 35"));
check("scripts defer ola 38",
  ["pcefood-data.js", "ipdetail-data.js",
   "capmarkets-data.js", "highdiv-data.js", "wave38.js"]
    .every(f => html.includes(f)));
check("tira >=136 entradas", (html.match(/id="strip-/g) || []).length >= 136);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 38: todo OK");
process.exit(failures ? 1 : 0);
