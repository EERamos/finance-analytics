"use strict";
/* Validación web ola 43 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-43 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 43 JS == Python.
   Uso: node tests/validate_wave43.js  (exit != 0 si algo falla) */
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
  "pcefin-data.js", "structhealthed-data.js",
  "chinainternet-data.js", "widemoat-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pf = load("pcefin_summary.json"),
      hd = load("structhealthed_summary.json"),
      kw = load("chinainternet_summary.json"),
      mo = load("widemoat_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-43 + polish ejecutan sin error con stub DOM", true);
check("tira edición CLXXXVII-CLXXXX con cifras",
  els["strip-pcefin"].textContent.includes(fmt(pf.current.ins_fin_pct, 1)) &&
  els["strip-structhealthed"].textContent.includes(fmt(hd.current.health_pair_pct, 1)) &&
  els["strip-chinainternet"].textContent.includes(fmt(kw.current.kweb.cagr_pct, 1)) &&
  els["strip-widemoat"].textContent.includes(fmt(mo.current.moat.cagr_pct, 1)));
check("intro finanzas declara pivote anual, CLV y depósito no puro",
  els["pfn-intro"].innerHTML.includes(fmt(pf.current.ins_fin_pct, 1)) &&
  els["pfn-intro"].innerHTML.includes("CLV") &&
  els["pfn-intro"].innerHTML.includes("pivote"));
check("intro salud/educación declara anual y CLXXXIV",
  els["hde-intro"].innerHTML.includes(fmt(hd.current.health_pair_pct, 1)) &&
  els["hde-intro"].innerHTML.includes("CLXXXIV") &&
  els["hde-intro"].innerHTML.includes("anual"));
check("intro KWEB/CQQQ declara corr, comisiones y FXI",
  els["kwb-intro"].innerHTML.includes(fmt(kw.current.corr_kweb_cqqq, 2)) &&
  els["kwb-intro"].innerHTML.includes("Comisiones") &&
  els["kwb-intro"].innerHTML.includes("FXI"));
check("intro MOAT/MOTI declara comisiones y contraste QUAL/COWZ",
  els["moa-intro"].innerHTML.includes(fmt(mo.current.moti.cagr_pct, 1)) &&
  els["moa-intro"].innerHTML.includes("0,46") &&
  els["moa-intro"].innerHTML.includes("QUAL") &&
  els["moa-intro"].innerHTML.includes("COWZ"));

/* JS == Python: bucket finanzas, bucket salud, mezclas */
const W43 = sandbox.FA_WAVE43;
let pfOk = true;
for (const g of pf.scenario_grid) {
  const r = W43.pceFinRow(g.ins_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) pfOk = false;
}
check("bucket finanzas JS == Python (30..65%)", pfOk);
let hdOk = true;
for (const g of hd.scenario_grid) {
  const r = W43.structHealthEdRow(g.health_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) hdOk = false;
}
check("bucket salud JS == Python (45..88%)", hdOk);
let kwOk = true;
for (const g of kw.scenario_grid) {
  const r = W43.chinaInternetRow(g.weight_kweb_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) kwOk = false;
}
check("mezcla KWEB/CQQQ JS == Python (0..100%)", kwOk);
let moOk = true;
for (const g of mo.scenario_grid) {
  const r = W43.wideMoatRow(g.weight_moat_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) moOk = false;
}
check("mezcla MOAT/MOTI JS == Python (0..100%)", moOk);

const pfS = sandbox.PCEFIN_DATA.series,
      hdS = sandbox.STRUCTHEALTHED_DATA.series,
      kwS = sandbox.CHINAINTERNET_DATA.series,
      moS = sandbox.WIDEMOAT_DATA.series;
check("series ola 43 alineadas",
  pfS.ins.length === pfS.dates.length &&
  pfS.imp.length === pfS.dates.length &&
  pfS.chg.length === pfS.dates.length &&
  hdS.health.length === hdS.dates.length &&
  hdS.education.length === hdS.dates.length &&
  hdS.healthcomm.length === hdS.dates.length &&
  hdS.educationother.length === hdS.dates.length &&
  kwS.kweb.length === kwS.dates.length &&
  kwS.cqqq.length === kwS.dates.length &&
  kwS.spy.length === kwS.dates.length &&
  moS.moat.length === moS.dates.length &&
  moS.moti.length === moS.dates.length &&
  moS.spy.length === moS.dates.length);

try {
  els["pfn-scenario"].value = "65";
  els["pfn-scenario"]._ev.input();
  check("slider finanzas 65% reproduce rejilla Python",
    els["pfn-readout"].textContent.includes(
      pf.scenario_grid[pf.scenario_grid.length - 1].bucket));
  els["hde-scenario"].value = "88";
  els["hde-scenario"]._ev.input();
  check("slider salud 88% reproduce bucket Python",
    els["hde-readout"].textContent.includes(
      hd.scenario_grid[hd.scenario_grid.length - 1].bucket));
  els["hde-scenario"].value = "71"; els["hde-scenario"]._ev.input();
  els["kwb-scenario"].value = "100";
  els["kwb-scenario"]._ev.input();
  check("slider KWEB 100% reproduce mezcla Python",
    els["kwb-readout"].textContent.includes(
      fmt(kw.scenario_grid[kw.scenario_grid.length - 1].cagr_pct, 1)));
  els["kwb-scenario"].value = "50"; els["kwb-scenario"]._ev.input();
  els["moa-scenario"].value = "100";
  els["moa-scenario"]._ev.input();
  check("slider MOAT 100% reproduce mezcla Python",
    els["moa-readout"].textContent.includes(
      fmt(mo.scenario_grid[mo.scenario_grid.length - 1].cagr_pct, 1)));
  els["moa-scenario"].value = "50"; els["moa-scenario"]._ev.input();
  els["pfn-show-chg"].checked = false;
  els["pfn-show-chg"]._ev.change();
  els["hde-show-educationother"].checked = false;
  els["hde-show-educationother"]._ev.change();
  els["kwb-show-spy"].checked = false;
  els["kwb-show-spy"]._ev.change();
  els["moa-show-spy"].checked = false;
  els["moa-show-spy"]._ev.change();
  els["pfn-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["hde-chart"]._ev.mousemove({ clientX: 450 });
  els["kwb-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["moa-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 43 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLXXXVII-CLXXXX + riesgos CLXXXXI",
  ["CLXXXVII.", "CLXXXVIII.", "CLXXXIX.", "CLXXXX.", "CLXXXXI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 40 en CSS", css.includes("ola 43") && css.includes("polish 40"));
check("scripts defer ola 43",
  ["pcefin-data.js", "structhealthed-data.js",
   "chinainternet-data.js", "widemoat-data.js", "wave43.js"]
    .every(f => html.includes(f)));
check("tira >=156 entradas (ola 44 amplía a 160)", (html.match(/id="strip-/g) || []).length >= 156);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 43: todo OK");
process.exit(failures ? 1 : 0);
