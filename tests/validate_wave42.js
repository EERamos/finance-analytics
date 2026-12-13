"use strict";
/* Validación web ola 42 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-42 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 42 JS == Python.
   Uso: node tests/validate_wave42.js  (exit != 0 si algo falla) */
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
  "pcerecgoods-data.js", "structoffice-data.js",
  "cleanpbw-data.js", "multifactor-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






check("olas 1-42 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const rc = load("pcerecgoods_summary.json"),
      of = load("structoffice_summary.json"),
      cl = load("cleanpbw_summary.json"),
      ml = load("multifactor_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CLXXXIII-CLXXXVI con cifras",
  els["strip-pcerecgoods"].textContent.includes(fmt(rc.current.goods_total_pct, 1)) &&
  els["strip-structoffice"].textContent.includes(fmt(of.current.office_pair_pct, 1)) &&
  els["strip-cleanpbw"].textContent.includes(fmt(cl.current.pbw.cagr_pct, 1)) &&
  els["strip-multifactor"].textContent.includes(fmt(ml.current.gslc.cagr_pct, 1)));
check("intro recreación declara total calculado y CLXIII",
  els["rcr-intro"].innerHTML.includes(fmt(rc.current.goods_total_pct, 1)) &&
  els["rcr-intro"].innerHTML.includes("CLXIII") &&
  els["rcr-intro"].innerHTML.includes("calculado"));
check("intro oficina declara pivote anual y CLXIV",
  els["ofl-intro"].innerHTML.includes(fmt(of.current.office_pair_pct, 1)) &&
  els["ofl-intro"].innerHTML.includes("CLXIV") &&
  els["ofl-intro"].innerHTML.includes("pivote"));
check("intro PBW/QCLN declara corr, comisiones y LXI",
  els["cln-intro"].innerHTML.includes(fmt(cl.current.corr_pbw_qcln, 2)) &&
  els["cln-intro"].innerHTML.includes("Comisiones") &&
  els["cln-intro"].innerHTML.includes("LXI"));
check("intro GSLC/LRGF declara comisiones y pivote QUAL",
  els["mlt-intro"].innerHTML.includes(fmt(ml.current.lrgf.cagr_pct, 1)) &&
  els["mlt-intro"].innerHTML.includes("0,09") &&
  els["mlt-intro"].innerHTML.includes("QUAL"));

/* JS == Python: bucket recreación, bucket oficina, mezclas */
const W42 = sandbox.FA_WAVE42;
let rcOk = true;
for (const g of rc.scenario_grid) {
  const r = W42.pceRecGoodsRow(g.goods_share_pct);
  if (Math.abs(r.gdp_fwd4_median_pct - g.gdp_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) rcOk = false;
}
check("bucket recreación JS == Python (38..56%)", rcOk);
let ofOk = true;
for (const g of of.scenario_grid) {
  const r = W42.structOfficeRow(g.office_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) ofOk = false;
}
check("bucket oficina JS == Python (55..88%)", ofOk);
let clOk = true;
for (const g of cl.scenario_grid) {
  const r = W42.cleanPbwRow(g.weight_pbw_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) clOk = false;
}
check("mezcla PBW/QCLN JS == Python (0..100%)", clOk);
let mlOk = true;
for (const g of ml.scenario_grid) {
  const r = W42.multifactorRow(g.weight_gslc_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) mlOk = false;
}
check("mezcla GSLC/LRGF JS == Python (0..100%)", mlOk);

const rcS = sandbox.PCERECGOODS_DATA.series,
      ofS = sandbox.STRUCTOFFICE_DATA.series,
      clS = sandbox.CLEANPBW_DATA.series,
      mlS = sandbox.MULTIFACTOR_DATA.series;
check("series ola 42 alineadas",
  rcS.goods.length === rcS.dates.length &&
  rcS.serv.length === rcS.dates.length &&
  rcS.totalpce.length === rcS.dates.length &&
  ofS.office.length === ofS.dates.length &&
  ofS.lodging.length === ofS.dates.length &&
  ofS.officecomm.length === ofS.dates.length &&
  ofS.lodgingother.length === ofS.dates.length &&
  clS.pbw.length === clS.dates.length &&
  clS.qcln.length === clS.dates.length &&
  clS.spy.length === clS.dates.length &&
  mlS.gslc.length === mlS.dates.length &&
  mlS.lrgf.length === mlS.dates.length &&
  mlS.spy.length === mlS.dates.length);

try {
  els["rcr-scenario"].value = "56";
  els["rcr-scenario"]._ev.input();
  check("slider recreación 56% reproduce rejilla Python",
    els["rcr-readout"].textContent.includes(
      rc.scenario_grid[rc.scenario_grid.length - 1].bucket));
  els["ofl-scenario"].value = "88";
  els["ofl-scenario"]._ev.input();
  check("slider oficina 88% reproduce bucket Python",
    els["ofl-readout"].textContent.includes(
      of.scenario_grid[of.scenario_grid.length - 1].bucket));
  els["ofl-scenario"].value = "80"; els["ofl-scenario"]._ev.input();
  els["cln-scenario"].value = "100";
  els["cln-scenario"]._ev.input();
  check("slider PBW 100% reproduce mezcla Python",
    els["cln-readout"].textContent.includes(
      fmt(cl.scenario_grid[cl.scenario_grid.length - 1].cagr_pct, 1)));
  els["cln-scenario"].value = "50"; els["cln-scenario"]._ev.input();
  els["mlt-scenario"].value = "100";
  els["mlt-scenario"]._ev.input();
  check("slider GSLC 100% reproduce mezcla Python",
    els["mlt-readout"].textContent.includes(
      fmt(ml.scenario_grid[ml.scenario_grid.length - 1].cagr_pct, 1)));
  els["mlt-scenario"].value = "50"; els["mlt-scenario"]._ev.input();
  els["rcr-show-totalpce"].checked = false;
  els["rcr-show-totalpce"]._ev.change();
  els["ofl-show-lodgingother"].checked = false;
  els["ofl-show-lodgingother"]._ev.change();
  els["cln-show-spy"].checked = false;
  els["cln-show-spy"]._ev.change();
  els["mlt-show-spy"].checked = false;
  els["mlt-show-spy"]._ev.change();
  els["rcr-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["ofl-chart"]._ev.mousemove({ clientX: 450 });
  els["cln-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["mlt-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 42 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLXXXIII-CLXXXVI + riesgos CLXXXVII",
  ["CLXXXIII.", "CLXXXIV.", "CLXXXV.", "CLXXXVI.", "CLXXXVII."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 39 en CSS", css.includes("ola 42") && css.includes("polish 39"));
check("scripts defer ola 42",
  ["pcerecgoods-data.js", "structoffice-data.js",
   "cleanpbw-data.js", "multifactor-data.js", "wave42.js"]
    .every(f => html.includes(f)));
check("tira >=152 entradas", (html.match(/id="strip-/g) || []).length >= 152);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 42: todo OK");
process.exit(failures ? 1 : 0);
