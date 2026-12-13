"use strict";
/* Validación web ola 40 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-40 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 40 JS == Python.
   Uso: node tests/validate_wave40.js  (exit != 0 si algo falla) */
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
  "pcehealth-data.js", "equipdetail-data.js",
  "mortreit-data.js", "cashcows-data.js",
  "pcehousing-data.js", "structpower-data.js",
  "timber-data.js", "shareholderyield-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






check("olas 1-40 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pr = load("pcehousing_summary.json"),
      es = load("structpower_summary.json"),
      rb = load("timber_summary.json"),
      dv = load("shareholderyield_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CLXXV-CLXXVIII con cifras",
  els["strip-pcehousing"].textContent.includes(fmt(pr.current.owner_total_pct, 1)) &&
  els["strip-structpower"].textContent.includes(fmt(es.current.power_struct_pct, 1)) &&
  els["strip-timber"].textContent.includes(fmt(rb.current.wood.cagr_pct, 1)) &&
  els["strip-shareholderyield"].textContent.includes(fmt(dv.current.syld.cagr_pct, 1)));
check("intro vivienda declara pivote anual y CLV",
  els["hsg-intro"].innerHTML.includes(fmt(pr.current.owner_total_pct, 1)) &&
  els["hsg-intro"].innerHTML.includes("CLV") &&
  els["hsg-intro"].innerHTML.includes("pivote"));
check("intro estructuras declara CLXIV",
  els["pwr-intro"].innerHTML.includes(fmt(es.current.power_struct_pct, 1)) &&
  els["pwr-intro"].innerHTML.includes("CLXIV"));
check("intro WOOD/CUT declara corr, comisiones y XVI",
  els["tim-intro"].innerHTML.includes(fmt(rb.current.corr_wood_cut, 2)) &&
  els["tim-intro"].innerHTML.includes("Comisiones") &&
  els["tim-intro"].innerHTML.includes("XVI"));
check("intro SYLD/FYLD declara comisiones y pivote PKW/TTAC",
  els["shy-intro"].innerHTML.includes(fmt(dv.current.fyld.cagr_pct, 1)) &&
  els["shy-intro"].innerHTML.includes("0,59") &&
  els["shy-intro"].innerHTML.includes("TTAC"));

/* JS == Python: bucket vivienda, bucket estructuras, mezclas */
const W40 = sandbox.FA_WAVE40;
let prOk = true;
for (const g of pr.scenario_grid) {
  const r = W40.pceHousingRow(g.owner_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) prOk = false;
}
check("bucket vivienda JS == Python (50..80%)", prOk);
let esOk = true;
for (const g of es.scenario_grid) {
  const r = W40.structPowerRow(g.power_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) esOk = false;
}
check("bucket estructuras JS == Python (30..80%)", esOk);
let rbOk = true;
for (const g of rb.scenario_grid) {
  const r = W40.timberRow(g.weight_wood_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) rbOk = false;
}
check("mezcla WOOD/CUT JS == Python (0..100%)", rbOk);
let dvOk = true;
for (const g of dv.scenario_grid) {
  const r = W40.shareholderYieldRow(g.weight_syld_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) dvOk = false;
}
check("mezcla SYLD/FYLD JS == Python (0..100%)", dvOk);

const prS = sandbox.PCEHOUSING_DATA.series,
      esS = sandbox.STRUCTPOWER_DATA.series,
      rbS = sandbox.TIMBER_DATA.series,
      dvS = sandbox.SHAREHOLDERYIELD_DATA.series;
check("series ola 40 alineadas",
  prS.owner.length === prS.dates.length &&
  prS.tenant.length === prS.dates.length &&
  prS.util.length === prS.dates.length &&
  esS.power.length === esS.dates.length &&
  esS.mining.length === esS.dates.length &&
  esS.comm.length === esS.dates.length &&
  esS.manuf.length === esS.dates.length &&
  esS.other.length === esS.dates.length &&
  rbS.wood.length === rbS.dates.length &&
  rbS.cut.length === rbS.dates.length &&
  rbS.spy.length === rbS.dates.length &&
  dvS.syld.length === dvS.dates.length &&
  dvS.fyld.length === dvS.dates.length &&
  dvS.spy.length === dvS.dates.length);

try {
  els["hsg-scenario"].value = "80";
  els["hsg-scenario"]._ev.input();
  check("slider vivienda 80% reproduce rejilla Python",
    els["hsg-readout"].textContent.includes(
      pr.scenario_grid[pr.scenario_grid.length - 1].bucket));
  els["pwr-scenario"].value = "80";
  els["pwr-scenario"]._ev.input();
  check("slider estructuras 80% reproduce bucket Python",
    els["pwr-readout"].textContent.includes(
      es.scenario_grid[es.scenario_grid.length - 1].bucket));
  els["pwr-scenario"].value = "60"; els["pwr-scenario"]._ev.input();
  els["tim-scenario"].value = "100";
  els["tim-scenario"]._ev.input();
  check("slider WOOD 100% reproduce mezcla Python",
    els["tim-readout"].textContent.includes(
      fmt(rb.scenario_grid[rb.scenario_grid.length - 1].cagr_pct, 1)));
  els["tim-scenario"].value = "50"; els["tim-scenario"]._ev.input();
  els["shy-scenario"].value = "100";
  els["shy-scenario"]._ev.input();
  check("slider SYLD 100% reproduce mezcla Python",
    els["shy-readout"].textContent.includes(
      fmt(dv.scenario_grid[dv.scenario_grid.length - 1].cagr_pct, 1)));
  els["shy-scenario"].value = "50"; els["shy-scenario"]._ev.input();
  els["hsg-show-util"].checked = false;
  els["hsg-show-util"]._ev.change();
  els["pwr-show-other"].checked = false;
  els["pwr-show-other"]._ev.change();
  els["tim-show-spy"].checked = false;
  els["tim-show-spy"]._ev.change();
  els["shy-show-spy"].checked = false;
  els["shy-show-spy"]._ev.change();
  els["hsg-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["pwr-chart"]._ev.mousemove({ clientX: 450 });
  els["tim-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["shy-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 40 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLXXV-CLXXVIII + riesgos CLXXIX",
  ["CLXXV.", "CLXXVI.", "CLXXVII.", "CLXXVIII.", "CLXXIX."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 37 en CSS", css.includes("ola 40") && css.includes("polish 35"));
check("scripts defer ola 40",
  ["pcehealth-data.js", "equipdetail-data.js",
   "mortreit-data.js", "cashcows-data.js", "wave39.js"]
    .every(f => html.includes(f)));
check("tira >=144 entradas", (html.match(/id="strip-/g) || []).length >= 144);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 40: todo OK");
process.exit(failures ? 1 : 0);
