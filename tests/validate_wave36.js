"use strict";
/* Validación web ola 36 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-36 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 36 JS == Python.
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave36.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






check("olas 1-36 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pg = load("pcegoods_summary.json"),
      ei = load("equipip_summary.json"),
      ins = load("insurance_summary.json"),
      lg = load("largecap_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CLIX-CLXII con cifras",
  els["strip-pcegoods"].textContent.includes(fmt(pg.current.mf_pce_pct, 1)) &&
  els["strip-equipip"].textContent.includes(fmt(ei.current.ip_equipip_pct, 1)) &&
  els["strip-insurance"].textContent.includes(fmt(ins.current.kie.cagr_pct, 1)) &&
  els["strip-largecap"].textContent.includes(fmt(lg.current.ivv.cagr_pct, 1)));
check("intro bienes PCE declara mínimo y CLI/CLV",
  els["pgd-intro"].innerHTML.includes(fmt(pg.current.food_pce_pct, 1)) &&
  els["pgd-intro"].innerHTML.includes("CLI") &&
  els["pgd-intro"].innerHTML.includes("CLV"));
check("intro equipo/IP declara PNFI y CXXV",
  els["eip-intro"].innerHTML.includes(fmt(ei.current.ip_pnfi_pct, 1)) &&
  els["eip-intro"].innerHTML.includes("CXXV"));
check("intro KIE declara corr, comisiones y CLVII",
  els["ins-intro"].innerHTML.includes(fmt(ins.current.corr_kie_iak, 2)) &&
  els["ins-intro"].innerHTML.includes("Comisiones") &&
  els["ins-intro"].innerHTML.includes("CLVII"));
check("intro IVV/VOO declara comisiones y CXLVI",
  els["lgc-intro"].innerHTML.includes(fmt(lg.current.voo.cagr_pct, 1)) &&
  els["lgc-intro"].innerHTML.includes("0,03") &&
  els["lgc-intro"].innerHTML.includes("CXLVI"));

/* JS == Python: bucket vehículos, bucket IP, mezclas */
const W36 = sandbox.FA_WAVE36;
let pgOk = true;
for (const g of pg.scenario_grid) {
  const r = W36.pceGoodsRow(g.motor_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) pgOk = false;
}
check("bucket vehículos JS == Python (2..6%)", pgOk);
let eiOk = true;
for (const g of ei.scenario_grid) {
  const r = W36.equipIpRow(g.ip_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) eiOk = false;
}
check("bucket IP JS == Python (15..60%)", eiOk);
let insOk = true;
for (const g of ins.scenario_grid) {
  const r = W36.insuranceRow(g.weight_kie_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) insOk = false;
}
check("mezcla KIE/IAK JS == Python (0..100%)", insOk);
let lgOk = true;
for (const g of lg.scenario_grid) {
  const r = W36.largecapRow(g.weight_ivv_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) lgOk = false;
}
check("mezcla IVV/VOO JS == Python (0..100%)", lgOk);

const pgS = sandbox.PCEGOODS_DATA.series,
      eiS = sandbox.EQUIPIP_DATA.series,
      insS = sandbox.INSURANCE_DATA.series,
      lgS = sandbox.LARGECAP_DATA.series;
check("series ola 36 alineadas",
  pgS.motor.length === pgS.dates.length &&
  pgS.food.length === pgS.dates.length &&
  pgS.mf.length === pgS.dates.length &&
  eiS.equip.length === eiS.dates.length &&
  eiS.ip.length === eiS.dates.length &&
  eiS.struct.length === eiS.dates.length &&
  insS.kie.length === insS.dates.length &&
  insS.iak.length === insS.dates.length &&
  insS.spy.length === insS.dates.length &&
  lgS.ivv.length === lgS.dates.length &&
  lgS.voo.length === lgS.dates.length &&
  lgS.spy.length === lgS.dates.length);

try {
  els["pgd-scenario"].value = "6";
  els["pgd-scenario"]._ev.input();
  check("slider vehículos 6% reproduce rejilla Python",
    els["pgd-readout"].textContent.includes(
      pg.scenario_grid[pg.scenario_grid.length - 1].bucket));
  els["eip-scenario"].value = "60";
  els["eip-scenario"]._ev.input();
  check("slider IP 60% reproduce bucket Python",
    els["eip-readout"].textContent.includes(
      ei.scenario_grid[ei.scenario_grid.length - 1].bucket));
  els["eip-scenario"].value = "50"; els["eip-scenario"]._ev.input();
  els["ins-scenario"].value = "100";
  els["ins-scenario"]._ev.input();
  check("slider KIE 100% reproduce mezcla Python",
    els["ins-readout"].textContent.includes(
      fmt(ins.scenario_grid[ins.scenario_grid.length - 1].cagr_pct, 1)));
  els["ins-scenario"].value = "50"; els["ins-scenario"]._ev.input();
  els["lgc-scenario"].value = "100";
  els["lgc-scenario"]._ev.input();
  check("slider IVV 100% reproduce mezcla Python",
    els["lgc-readout"].textContent.includes(
      fmt(lg.scenario_grid[lg.scenario_grid.length - 1].cagr_pct, 1)));
  els["lgc-scenario"].value = "50"; els["lgc-scenario"]._ev.input();
  els["pgd-show-motor"].checked = false;
  els["pgd-show-motor"]._ev.change();
  els["eip-show-struct"].checked = false;
  els["eip-show-struct"]._ev.change();
  els["ins-show-spy"].checked = false;
  els["ins-show-spy"]._ev.change();
  els["lgc-show-spy"].checked = false;
  els["lgc-show-spy"]._ev.change();
  els["pgd-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["eip-chart"]._ev.mousemove({ clientX: 450 });
  els["ins-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["lgc-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 36 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLIX-CLXII + riesgos CLXIII",
  ["CLIX.", "CLX.", "CLXI.", "CLXII.", "CLXIII."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 33 en CSS", css.includes("ola 36") && css.includes("polish 33"));
check("scripts defer ola 36",
  ["pceserv-data.js", "residnonres-data.js",
   "fintech-data.js", "midcap-data.js",
   "pcegoods-data.js", "equipip-data.js",
   "insurance-data.js", "largecap-data.js", "wave35.js", "wave36.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 36: todo OK");
process.exit(failures ? 1 : 0);
