"use strict";
/* Validación web ola 35 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-35 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 35 JS == Python.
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
  "pceserv-data.js", "residnonres-data.js",
  "fintech-data.js", "midcap-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}





check("olas 1-35 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const ps = load("pceserv_summary.json"),
      rn = load("residnonres_summary.json"),
      ft = load("fintech_summary.json"),
      md = load("midcap_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CLV-CLVIII con cifras",
  els["strip-pceserv"].textContent.includes(fmt(ps.current.hh_pce_pct, 1)) &&
  els["strip-residnonres"].textContent.includes(fmt(rn.current.resid_gdp_pct, 1)) &&
  els["strip-fintech"].textContent.includes(fmt(ft.current.finx.cagr_pct, 1)) &&
  els["strip-midcap"].textContent.includes(fmt(md.current.ijh.cagr_pct, 1)));
check("intro servicios PCE declara cuotas y CLI",
  els["psd-intro"].innerHTML.includes(fmt(ps.current.health_pce_pct, 1)) &&
  els["psd-intro"].innerHTML.includes("CLI"));
check("intro residencial declara PIB y CXXV/CIX",
  els["rni-intro"].innerHTML.includes(fmt(rn.current.nonres_gdp_pct, 1)) &&
  els["rni-intro"].innerHTML.includes("CXXV") &&
  els["rni-intro"].innerHTML.includes("CIX"));
check("intro FINX declara corr, comisiones y CLIII",
  els["ftx-intro"].innerHTML.includes(fmt(ft.current.corr_finx_ipay, 2)) &&
  els["ftx-intro"].innerHTML.includes("Comisiones") &&
  els["ftx-intro"].innerHTML.includes("CLIII"));
check("intro IJH/VO declara comisiones y CXXVII",
  els["mdc-intro"].innerHTML.includes(fmt(md.current.vo.cagr_pct, 1)) &&
  els["mdc-intro"].innerHTML.includes("0,05") &&
  els["mdc-intro"].innerHTML.includes("CXXVII"));

/* JS == Python: bucket salud+vivienda, bucket residencial, mezclas */
const W35 = sandbox.FA_WAVE35;
let psOk = true;
for (const g of ps.scenario_grid) {
  const r = W35.pceServRow(g.hh_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) psOk = false;
}
check("bucket salud+vivienda JS == Python (15..35%)", psOk);
let rnOk = true;
for (const g of rn.scenario_grid) {
  const r = W35.residRow(g.resid_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) rnOk = false;
}
check("bucket residencial JS == Python (2,5..6,5%)", rnOk);
let ftOk = true;
for (const g of ft.scenario_grid) {
  const r = W35.fintechRow(g.weight_finx_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) ftOk = false;
}
check("mezcla FINX/IPAY JS == Python (0..100%)", ftOk);
let mdOk = true;
for (const g of md.scenario_grid) {
  const r = W35.midcapRow(g.weight_ijh_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) mdOk = false;
}
check("mezcla IJH/VO JS == Python (0..100%)", mdOk);

const psS = sandbox.PCESERV_DATA.series,
      rnS = sandbox.RESIDNONRES_DATA.series,
      ftS = sandbox.FINTECH_DATA.series,
      mdS = sandbox.MIDCAP_DATA.series;
check("series ola 35 alineadas",
  psS.health.length === psS.dates.length &&
  psS.housing.length === psS.dates.length &&
  psS.fin.length === psS.dates.length &&
  psS.hh.length === psS.dates.length &&
  rnS.resid.length === rnS.dates.length &&
  rnS.nonres.length === rnS.dates.length &&
  rnS.fixed.length === rnS.dates.length &&
  ftS.finx.length === ftS.dates.length &&
  ftS.ipay.length === ftS.dates.length &&
  ftS.spy.length === ftS.dates.length &&
  mdS.ijh.length === mdS.dates.length &&
  mdS.vo.length === mdS.dates.length &&
  mdS.spy.length === mdS.dates.length);

try {
  els["psd-scenario"].value = "35";
  els["psd-scenario"]._ev.input();
  check("slider salud+vivienda 35% reproduce rejilla Python",
    els["psd-readout"].textContent.includes(
      ps.scenario_grid[ps.scenario_grid.length - 1].bucket));
  els["rni-scenario"].value = "6.5";
  els["rni-scenario"]._ev.input();
  check("slider residencial 6,5% reproduce bucket Python",
    els["rni-readout"].textContent.includes(
      rn.scenario_grid[rn.scenario_grid.length - 1].bucket));
  els["rni-scenario"].value = "3.5"; els["rni-scenario"]._ev.input();
  els["ftx-scenario"].value = "100";
  els["ftx-scenario"]._ev.input();
  check("slider FINX 100% reproduce mezcla Python",
    els["ftx-readout"].textContent.includes(
      fmt(ft.scenario_grid[ft.scenario_grid.length - 1].cagr_pct, 1)));
  els["ftx-scenario"].value = "50"; els["ftx-scenario"]._ev.input();
  els["mdc-scenario"].value = "100";
  els["mdc-scenario"]._ev.input();
  check("slider IJH 100% reproduce mezcla Python",
    els["mdc-readout"].textContent.includes(
      fmt(md.scenario_grid[md.scenario_grid.length - 1].cagr_pct, 1)));
  els["mdc-scenario"].value = "50"; els["mdc-scenario"]._ev.input();
  els["psd-show-fin"].checked = false;
  els["psd-show-fin"]._ev.change();
  els["rni-show-resid"].checked = false;
  els["rni-show-resid"]._ev.change();
  els["ftx-show-spy"].checked = false;
  els["ftx-show-spy"]._ev.change();
  els["mdc-show-spy"].checked = false;
  els["mdc-show-spy"]._ev.change();
  els["psd-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["rni-chart"]._ev.mousemove({ clientX: 450 });
  els["ftx-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["mdc-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 35 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLV-CLVIII + riesgos CLIX",
  ["CLV.", "CLVI.", "CLVII.", "CLVIII.", "CLIX."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 32 en CSS", css.includes("ola 35") && css.includes("polish 32"));
check("scripts defer ola 35",
  ["pcecomp-data.js", "invfixed-data.js",
   "blockchain-data.js", "smallcap-data.js",
   "pceserv-data.js", "residnonres-data.js",
   "fintech-data.js", "midcap-data.js", "wave34.js", "wave35.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 35: todo OK");
process.exit(failures ? 1 : 0);
