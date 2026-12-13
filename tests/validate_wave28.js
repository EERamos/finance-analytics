"use strict";
/* Validación web ola 28 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-27 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 28 JS == Python.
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}




check("olas 1-28 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const cm = load("corpmargin_summary.json"),
      bi = load("bizinvest_summary.json"),
      gn = load("genomics_summary.json"),
      mq = load("midcapquality_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CXXIV-CXXVII con cifras",
  els["strip-corpmargin"].textContent.includes(fmt(cm.current.margin_after_pct, 1)) &&
  els["strip-bizinvest"].textContent.includes(fmt(bi.current.equip_share_pct, 1)) &&
  els["strip-genomics"].textContent.includes(fmt(gn.current.arkg.cagr_pct, 1)) &&
  els["strip-midcapquality"].textContent.includes(fmt(mq.current.xmhq.cagr_pct, 1)));
check("intro margen declara denominador VA y LXX",
  els["cm-intro"].innerHTML.includes(fmt(cm.current.margin_after_pct, 1)) &&
  els["cm-intro"].innerHTML.includes("LXX"));
check("intro inversión declara gasto realizado y XCIX",
  els["bi-intro"].innerHTML.includes(fmt(bi.current.equip_share_pct, 1)) &&
  els["bi-intro"].innerHTML.includes("XCIX"));
check("intro genómica declara beta biotech y CXXI",
  els["gn-intro"].innerHTML.includes(fmt(gn.current.corr_arkg_idna, 2)) &&
  els["gn-intro"].innerHTML.includes("CXXI"));
check("intro XMHQ/DON declara distinto de CXXII y LXXXII",
  els["mc-intro"].innerHTML.includes(fmt(mq.current.don_dist_yield_pct, 1)) &&
  els["mc-intro"].innerHTML.includes("CXXII") &&
  els["mc-intro"].innerHTML.includes("LXXXII"));

/* JS == Python: bucket margen, bucket equipo, mezclas */
const W28 = sandbox.FA_WAVE28;
let cmOk = true;
for (const g of cm.scenario_grid) {
  const r = W28.marginRow(g.margin_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) cmOk = false;
}
check("bucket margen JS == Python (5..17%)", cmOk);
let biOk = true;
for (const g of bi.scenario_grid) {
  const r = W28.equipRow(g.equip_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) biOk = false;
}
check("bucket equipo JS == Python (4..8%)", biOk);
let gnOk = true;
for (const g of gn.scenario_grid) {
  const r = W28.genomicsRow(g.weight_arkg_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) gnOk = false;
}
check("mezcla ARKG/IDNA JS == Python (0..100%)", gnOk);
let mqOk = true;
for (const g of mq.scenario_grid) {
  const r = W28.midcapRow(g.weight_xmhq_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) mqOk = false;
}
check("mezcla XMHQ/DON JS == Python (0..100%)", mqOk);

const cmS = sandbox.CORPMARGIN_DATA.series,
      biS = sandbox.BIZINVEST_DATA.series,
      gnS = sandbox.GENOMICS_DATA.series,
      mqS = sandbox.MIDCAPQUALITY_DATA.series;
check("series ola 28 alineadas",
  cmS.margin.length === cmS.dates.length &&
  cmS.pre.length === cmS.dates.length &&
  cmS.comp.length === cmS.dates.length &&
  biS.equip.length === biS.dates.length &&
  biS.struct.length === biS.dates.length &&
  biS.ip.length === biS.dates.length &&
  gnS.arkg.length === gnS.dates.length &&
  gnS.idna.length === gnS.dates.length &&
  gnS.xbi.length === gnS.dates.length &&
  mqS.xmhq.length === mqS.dates.length &&
  mqS.don.length === mqS.dates.length &&
  mqS.ijh.length === mqS.dates.length);

try {
  els["cm-scenario"].value = "17";
  els["cm-scenario"]._ev.input();
  check("slider margen 17% reproduce rejilla Python",
    els["cm-readout"].textContent.includes(
      cm.scenario_grid[cm.scenario_grid.length - 1].bucket));
  els["cm-scenario"].value = "11"; els["cm-scenario"]._ev.input();
  els["bi-scenario"].value = "8";
  els["bi-scenario"]._ev.input();
  check("slider equipo 8% reproduce bucket Python",
    els["bi-readout"].textContent.includes(
      bi.scenario_grid[bi.scenario_grid.length - 1].bucket));
  els["bi-scenario"].value = "6"; els["bi-scenario"]._ev.input();
  els["gn-scenario"].value = "100";
  els["gn-scenario"]._ev.input();
  check("slider ARKG 100% reproduce mezcla Python",
    els["gn-readout"].textContent.includes(
      fmt(gn.scenario_grid[gn.scenario_grid.length - 1].cagr_pct, 1)));
  els["gn-scenario"].value = "50"; els["gn-scenario"]._ev.input();
  els["mc-scenario"].value = "100";
  els["mc-scenario"]._ev.input();
  check("slider XMHQ 100% reproduce mezcla Python",
    els["mc-readout"].textContent.includes(
      fmt(mq.scenario_grid[mq.scenario_grid.length - 1].cagr_pct, 1)));
  els["mc-scenario"].value = "50"; els["mc-scenario"]._ev.input();
  els["cm-show-comp"].checked = false;
  els["cm-show-comp"]._ev.change();
  els["bi-show-ip"].checked = false;
  els["bi-show-ip"]._ev.change();
  els["gn-show-xbi"].checked = false;
  els["gn-show-xbi"]._ev.change();
  els["mc-show-ijh"].checked = false;
  els["mc-show-ijh"]._ev.change();
  els["cm-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["bi-chart"]._ev.mousemove({ clientX: 450 });
  els["gn-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["mc-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 28 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CXXIV-CXXVII + riesgos CLI (renumerado ola 33)",
  ["CXXIV.", "CXXV.", "CXXVI.", "CXXVII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 25 en CSS", css.includes("ola 28") && css.includes("polish 25"));
check("scripts defer ola 28",
  ["personalincome-data.js", "networth-data.js",
   "robotics-data.js", "smallquality-data.js", "wave28.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 28: todo OK");
process.exit(failures ? 1 : 0);
