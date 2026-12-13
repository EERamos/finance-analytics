"use strict";
/* Validación web ola 34 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-34 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 34 JS == Python.
   Uso: node tests/validate_wave34.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}




check("olas 1-34 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pc = load("pcecomp_summary.json"),
      iv = load("invfixed_summary.json"),
      bc = load("blockchain_summary.json"),
      sc = load("smallcap_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CLI-CLIV con cifras",
  els["strip-pcecomp"].textContent.includes(fmt(pc.current.serv_share_pct, 1)) &&
  els["strip-invfixed"].textContent.includes(fmt(iv.current.inv_pp, 1)) &&
  els["strip-blockchain"].textContent.includes(fmt(bc.current.blok.cagr_pct, 1)) &&
  els["strip-smallcap"].textContent.includes(fmt(sc.current.ijr.cagr_pct, 1)));
check("intro PCE declara cuotas y CXV/LXXXIX",
  els["pc-intro"].innerHTML.includes(fmt(pc.current.serv_share_pct, 1)) &&
  els["pc-intro"].innerHTML.includes("CXV") &&
  els["pc-intro"].innerHTML.includes("LXXXIX"));
check("intro inventarios/fija declara pp y CXIV/CXLVIII",
  els["ifx-intro"].innerHTML.includes(fmt(iv.current.gdp_pct, 1)) &&
  els["ifx-intro"].innerHTML.includes("CXIV") &&
  els["ifx-intro"].innerHTML.includes("CXLVIII"));
check("intro BLOK declara corr, comisiones y BITQ",
  els["blk-intro"].innerHTML.includes(fmt(bc.current.corr_blok_bkch, 2)) &&
  els["blk-intro"].innerHTML.includes("Comisiones") &&
  els["blk-intro"].innerHTML.includes("BITQ"));
check("intro IJR/VB declara comisiones y XLVII",
  els["sml-intro"].innerHTML.includes(fmt(sc.current.vb.cagr_pct, 1)) &&
  els["sml-intro"].innerHTML.includes("0,06") &&
  els["sml-intro"].innerHTML.includes("XLVII"));

/* JS == Python: bucket servicios, bucket inventarios, mezclas */
const W34 = sandbox.FA_WAVE34;
let pcOk = true;
for (const g of pc.scenario_grid) {
  const r = W34.pceCompRow(g.services_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) pcOk = false;
}
check("bucket servicios PCE JS == Python (55..70%)", pcOk);
let ivOk = true;
for (const g of iv.scenario_grid) {
  const r = W34.invFixedRow(g.inv_pp);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) ivOk = false;
}
check("bucket inventarios JS == Python (-2..2 pp)", ivOk);
let bcOk = true;
for (const g of bc.scenario_grid) {
  const r = W34.blockchainRow(g.weight_blok_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) bcOk = false;
}
check("mezcla BLOK/BKCH JS == Python (0..100%)", bcOk);
let scOk = true;
for (const g of sc.scenario_grid) {
  const r = W34.smallcapRow(g.weight_ijr_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) scOk = false;
}
check("mezcla IJR/VB JS == Python (0..100%)", scOk);

const pcS = sandbox.PCECOMP_DATA.series,
      ivS = sandbox.INVFIXED_DATA.series,
      bcS = sandbox.BLOCKCHAIN_DATA.series,
      scS = sandbox.SMALLCAP_DATA.series;
check("series ola 34 alineadas",
  pcS.serv.length === pcS.dates.length &&
  pcS.nondur.length === pcS.dates.length &&
  pcS.dur.length === pcS.dates.length &&
  pcS.goods.length === pcS.dates.length &&
  ivS.fixed.length === ivS.dates.length &&
  ivS.inv.length === ivS.dates.length &&
  ivS.nonres.length === ivS.dates.length &&
  ivS.resid.length === ivS.dates.length &&
  bcS.blok.length === bcS.dates.length &&
  bcS.bkch.length === bcS.dates.length &&
  bcS.spy.length === bcS.dates.length &&
  scS.ijr.length === scS.dates.length &&
  scS.vb.length === scS.dates.length &&
  scS.spy.length === scS.dates.length);

try {
  els["pc-scenario"].value = "70";
  els["pc-scenario"]._ev.input();
  check("slider servicios 70% reproduce rejilla Python",
    els["pc-readout"].textContent.includes(
      pc.scenario_grid[pc.scenario_grid.length - 1].bucket));
  els["pc-scenario"].value = "68"; els["pc-scenario"]._ev.input();
  els["ifx-scenario"].value = "2";
  els["ifx-scenario"]._ev.input();
  check("slider inventarios 2 pp reproduce bucket Python",
    els["ifx-readout"].textContent.includes(
      iv.scenario_grid[iv.scenario_grid.length - 1].bucket));
  els["ifx-scenario"].value = "1"; els["ifx-scenario"]._ev.input();
  els["blk-scenario"].value = "100";
  els["blk-scenario"]._ev.input();
  check("slider BLOK 100% reproduce mezcla Python",
    els["blk-readout"].textContent.includes(
      fmt(bc.scenario_grid[bc.scenario_grid.length - 1].cagr_pct, 1)));
  els["blk-scenario"].value = "50"; els["blk-scenario"]._ev.input();
  els["sml-scenario"].value = "100";
  els["sml-scenario"]._ev.input();
  check("slider IJR 100% reproduce mezcla Python",
    els["sml-readout"].textContent.includes(
      fmt(sc.scenario_grid[sc.scenario_grid.length - 1].cagr_pct, 1)));
  els["sml-scenario"].value = "50"; els["sml-scenario"]._ev.input();
  els["pc-show-goods"].checked = false;
  els["pc-show-goods"]._ev.change();
  els["ifx-show-resid"].checked = false;
  els["ifx-show-resid"]._ev.change();
  els["blk-show-spy"].checked = false;
  els["blk-show-spy"]._ev.change();
  els["sml-show-spy"].checked = false;
  els["sml-show-spy"]._ev.change();
  els["pc-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["ifx-chart"]._ev.mousemove({ clientX: 450 });
  els["blk-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["sml-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 34 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLI-CLIV + riesgos CLV",
  ["CLI.", "CLII.", "CLIII.", "CLIV.", "CLV."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 31 en CSS", css.includes("ola 34") && css.includes("polish 31"));
check("scripts defer ola 34",
  ["fedexp-data.js", "netexports-data.js",
   "gaming-data.js", "totalmarket-data.js",
  "stateexp-data.js", "domestic-data.js",
  "quantum-data.js", "extendedmarket-data.js",
  "pcecomp-data.js", "invfixed-data.js",
  "blockchain-data.js", "smallcap-data.js", "wave32.js", "wave33.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 34: todo OK");
process.exit(failures ? 1 : 0);
