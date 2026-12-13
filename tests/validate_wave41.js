"use strict";
/* Validación web ola 41 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-41 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 41 JS == Python.
   Uso: node tests/validate_wave41.js  (exit != 0 si algo falla) */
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
  "pcetransport-data.js", "iporiginals-data.js",
  "water-data.js", "momentumq-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






check("olas 1-41 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const tr = load("pcetransport_summary.json"),
      io = load("iporiginals_summary.json"),
      wa = load("water_summary.json"),
      mm = load("momentumq_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CLXXIX-CLXXXII con cifras",
  els["strip-pcetransport"].textContent.includes(fmt(tr.current.vehicle_total_pct, 1)) &&
  els["strip-iporiginals"].textContent.includes(fmt(io.current.orig_iptot_pct, 1)) &&
  els["strip-water"].textContent.includes(fmt(wa.current.pho.cagr_pct, 1)) &&
  els["strip-momentumq"].textContent.includes(fmt(mm.current.qmom.cagr_pct, 1)));
check("intro transporte declara pivote anual y CLXIII",
  els["trn-intro"].innerHTML.includes(fmt(tr.current.vehicle_total_pct, 1)) &&
  els["trn-intro"].innerHTML.includes("CLXIII") &&
  els["trn-intro"].innerHTML.includes("pivote"));
check("intro originals declara CLXVIII y mínimo",
  els["ipo-intro"].innerHTML.includes(fmt(io.current.orig_iptot_pct, 1)) &&
  els["ipo-intro"].innerHTML.includes("CLXVIII"));
check("intro PHO/FIW declara corr, comisiones y XVI",
  els["wat-intro"].innerHTML.includes(fmt(wa.current.corr_pho_fiw, 2)) &&
  els["wat-intro"].innerHTML.includes("Comisiones") &&
  els["wat-intro"].innerHTML.includes("XVI"));
check("intro QMOM/SPMO declara comisiones y pivote MTUM/VMOT",
  els["mmq-intro"].innerHTML.includes(fmt(mm.current.spmo.cagr_pct, 1)) &&
  els["mmq-intro"].innerHTML.includes("0,28") &&
  els["mmq-intro"].innerHTML.includes("VMOT"));

/* JS == Python: bucket transporte, bucket originals, mezclas */
const W41 = sandbox.FA_WAVE41;
let trOk = true;
for (const g of tr.scenario_grid) {
  const r = W41.pceTransportRow(g.vehicle_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) trOk = false;
}
check("bucket transporte JS == Python (40..75%)", trOk);
let ioOk = true;
for (const g of io.scenario_grid) {
  const r = W41.ipOriginalsRow(g.orig_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) ioOk = false;
}
check("bucket originals JS == Python (5..35%)", ioOk);
let waOk = true;
for (const g of wa.scenario_grid) {
  const r = W41.waterRow(g.weight_pho_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) waOk = false;
}
check("mezcla PHO/FIW JS == Python (0..100%)", waOk);
let mmOk = true;
for (const g of mm.scenario_grid) {
  const r = W41.momentumQRow(g.weight_qmom_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) mmOk = false;
}
check("mezcla QMOM/SPMO JS == Python (0..100%)", mmOk);

const trS = sandbox.PCETRANSPORT_DATA.series,
      ioS = sandbox.IPORIGINALS_DATA.series,
      waS = sandbox.WATER_DATA.series,
      mmS = sandbox.MOMENTUMQ_DATA.series;
check("series ola 41 alineadas",
  trS.vehicle.length === trS.dates.length &&
  trS.public.length === trS.dates.length &&
  trS.maint.length === trS.dates.length &&
  trS.air.length === trS.dates.length &&
  ioS.orig.length === ioS.dates.length &&
  ioS.soft.length === ioS.dates.length &&
  ioS.rd.length === ioS.dates.length &&
  waS.pho.length === waS.dates.length &&
  waS.fiw.length === waS.dates.length &&
  waS.spy.length === waS.dates.length &&
  mmS.qmom.length === mmS.dates.length &&
  mmS.spmo.length === mmS.dates.length &&
  mmS.spy.length === mmS.dates.length);

try {
  els["trn-scenario"].value = "75";
  els["trn-scenario"]._ev.input();
  check("slider transporte 75% reproduce rejilla Python",
    els["trn-readout"].textContent.includes(
      tr.scenario_grid[tr.scenario_grid.length - 1].bucket));
  els["ipo-scenario"].value = "35";
  els["ipo-scenario"]._ev.input();
  check("slider originals 35% reproduce bucket Python",
    els["ipo-readout"].textContent.includes(
      io.scenario_grid[io.scenario_grid.length - 1].bucket));
  els["ipo-scenario"].value = "10"; els["ipo-scenario"]._ev.input();
  els["wat-scenario"].value = "100";
  els["wat-scenario"]._ev.input();
  check("slider PHO 100% reproduce mezcla Python",
    els["wat-readout"].textContent.includes(
      fmt(wa.scenario_grid[wa.scenario_grid.length - 1].cagr_pct, 1)));
  els["wat-scenario"].value = "50"; els["wat-scenario"]._ev.input();
  els["mmq-scenario"].value = "100";
  els["mmq-scenario"]._ev.input();
  check("slider QMOM 100% reproduce mezcla Python",
    els["mmq-readout"].textContent.includes(
      fmt(mm.scenario_grid[mm.scenario_grid.length - 1].cagr_pct, 1)));
  els["mmq-scenario"].value = "50"; els["mmq-scenario"]._ev.input();
  els["trn-show-air"].checked = false;
  els["trn-show-air"]._ev.change();
  els["ipo-show-rd"].checked = false;
  els["ipo-show-rd"]._ev.change();
  els["wat-show-spy"].checked = false;
  els["wat-show-spy"]._ev.change();
  els["mmq-show-spy"].checked = false;
  els["mmq-show-spy"]._ev.change();
  els["trn-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["ipo-chart"]._ev.mousemove({ clientX: 450 });
  els["wat-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["mmq-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 41 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLXXIX-CLXXXII + riesgos CLXXXIII",
  ["CLXXIX.", "CLXXX.", "CLXXXI.", "CLXXXII.", "CLXXXIII."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 38 en CSS", css.includes("ola 41") && css.includes("polish 38"));
check("scripts defer ola 41",
  ["pcetransport-data.js", "iporiginals-data.js",
   "water-data.js", "momentumq-data.js", "wave41.js"]
    .every(f => html.includes(f)));
check("tira >=148 entradas", (html.match(/id="strip-/g) || []).length >= 148);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 41: todo OK");
process.exit(failures ? 1 : 0);
