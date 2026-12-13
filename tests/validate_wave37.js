"use strict";
/* Validación web ola 37 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-37 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 37 JS == Python.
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
  "pcerec-data.js", "manufcomm-data.js",
  "regionalbanks-data.js", "divaristocrats-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave36.js", "wave37.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






check("olas 1-37 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pr = load("pcerec_summary.json"),
      es = load("manufcomm_summary.json"),
      rb = load("regionalbanks_summary.json"),
      dv = load("divaristocrats_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CLXIII-CLXVI con cifras",
  els["strip-pcerec"].textContent.includes(fmt(pr.current.rec_pce_pct, 1)) &&
  els["strip-structures"].textContent.includes(fmt(es.current.manuf_structtot_pct, 1)) &&
  els["strip-regionalbanks"].textContent.includes(fmt(rb.current.kre.cagr_pct, 1)) &&
  els["strip-divaristocrats"].textContent.includes(fmt(dv.current.sdy.cagr_pct, 1)));
check("intro recreación declara CLI/CLV/CLIX",
  els["prt-intro"].innerHTML.includes(fmt(pr.current.trans_pce_pct, 1)) &&
  els["prt-intro"].innerHTML.includes("CLI") &&
  els["prt-intro"].innerHTML.includes("CLV"));
check("intro estructuras declara CLX",
  els["est-intro"].innerHTML.includes(fmt(es.current.comm_structtot_pct, 1)) &&
  els["est-intro"].innerHTML.includes("CLX"));
check("intro KRE declara corr, comisiones y CLXI",
  els["rbn-intro"].innerHTML.includes(fmt(rb.current.corr_kre_iat, 2)) &&
  els["rbn-intro"].innerHTML.includes("Comisiones") &&
  els["rbn-intro"].innerHTML.includes("CLXI"));
check("intro SDY/DVY declara comisiones y CVII",
  els["dva-intro"].innerHTML.includes(fmt(dv.current.dvy.cagr_pct, 1)) &&
  els["dva-intro"].innerHTML.includes("0,35") &&
  els["dva-intro"].innerHTML.includes("CVII"));

/* JS == Python: bucket recreación, bucket comercial, mezclas */
const W37 = sandbox.FA_WAVE37;
let prOk = true;
for (const g of pr.scenario_grid) {
  const r = W37.pceRecRow(g.rec_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) prOk = false;
}
check("bucket recreación JS == Python (2,5..4,5%)", prOk);
let esOk = true;
for (const g of es.scenario_grid) {
  const r = W37.structuresRow(g.comm_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) esOk = false;
}
check("bucket comercial JS == Python (45..85%)", esOk);
let rbOk = true;
for (const g of rb.scenario_grid) {
  const r = W37.regionalBanksRow(g.weight_kre_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) rbOk = false;
}
check("mezcla KRE/IAT JS == Python (0..100%)", rbOk);
let dvOk = true;
for (const g of dv.scenario_grid) {
  const r = W37.divAristocratsRow(g.weight_sdy_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) dvOk = false;
}
check("mezcla SDY/DVY JS == Python (0..100%)", dvOk);

const prS = sandbox.PCEREC_DATA.series,
      esS = sandbox.MANUFCOMM_DATA.series,
      rbS = sandbox.REGIONALBANKS_DATA.series,
      dvS = sandbox.DIVARISTOCRATS_DATA.series;
check("series ola 37 alineadas",
  prS.rec.length === prS.dates.length &&
  prS.trans.length === prS.dates.length &&
  prS.rt.length === prS.dates.length &&
  esS.manuf.length === esS.dates.length &&
  esS.comm.length === esS.dates.length &&
  esS.other.length === esS.dates.length &&
  rbS.kre.length === rbS.dates.length &&
  rbS.iat.length === rbS.dates.length &&
  rbS.spy.length === rbS.dates.length &&
  dvS.sdy.length === dvS.dates.length &&
  dvS.dvy.length === dvS.dates.length &&
  dvS.spy.length === dvS.dates.length);

try {
  els["prt-scenario"].value = "4.5";
  els["prt-scenario"]._ev.input();
  check("slider recreación 4,5% reproduce rejilla Python",
    els["prt-readout"].textContent.includes(
      pr.scenario_grid[pr.scenario_grid.length - 1].bucket));
  els["est-scenario"].value = "85";
  els["est-scenario"]._ev.input();
  check("slider comercial 85% reproduce bucket Python",
    els["est-readout"].textContent.includes(
      es.scenario_grid[es.scenario_grid.length - 1].bucket));
  els["est-scenario"].value = "65"; els["est-scenario"]._ev.input();
  els["rbn-scenario"].value = "100";
  els["rbn-scenario"]._ev.input();
  check("slider KRE 100% reproduce mezcla Python",
    els["rbn-readout"].textContent.includes(
      fmt(rb.scenario_grid[rb.scenario_grid.length - 1].cagr_pct, 1)));
  els["rbn-scenario"].value = "50"; els["rbn-scenario"]._ev.input();
  els["dva-scenario"].value = "100";
  els["dva-scenario"]._ev.input();
  check("slider SDY 100% reproduce mezcla Python",
    els["dva-readout"].textContent.includes(
      fmt(dv.scenario_grid[dv.scenario_grid.length - 1].cagr_pct, 1)));
  els["dva-scenario"].value = "50"; els["dva-scenario"]._ev.input();
  els["prt-show-rec"].checked = false;
  els["prt-show-rec"]._ev.change();
  els["est-show-other"].checked = false;
  els["est-show-other"]._ev.change();
  els["rbn-show-spy"].checked = false;
  els["rbn-show-spy"]._ev.change();
  els["dva-show-spy"].checked = false;
  els["dva-show-spy"]._ev.change();
  els["prt-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["est-chart"]._ev.mousemove({ clientX: 450 });
  els["rbn-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["dva-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 37 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLXIII-CLXVI + riesgos CLXVII",
  ["CLXIII.", "CLXIV.", "CLXV.", "CLXVI.", "CLXVII."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 34 en CSS", css.includes("ola 37") && css.includes("polish 34"));
check("scripts defer ola 37",
  ["pcerec-data.js", "manufcomm-data.js",
   "regionalbanks-data.js", "divaristocrats-data.js", "wave37.js"]
    .every(f => html.includes(f)));
check("tira >=132 entradas (ola 38 amplía)", (html.match(/id="strip-/g) || []).length >= 132);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 37: todo OK");
process.exit(failures ? 1 : 0);
