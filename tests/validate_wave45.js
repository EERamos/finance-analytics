"use strict";
/* Validación web ola 45 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-45 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 45 JS == Python.
   Uso: node tests/validate_wave45.js  (exit != 0 si algo falla) */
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
  "pceother-data.js", "structpowcomm-data.js",
  "chinabroad-data.js", "divquality-data.js",
  "pcenonprofit-data.js", "structlodghealth-data.js",
  "india-data.js", "vigvym-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js", "wave44.js", "wave45.js",
  "polish.js", "polish41.js", "polish42.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pf = load("pcenonprofit_summary.json"),
      hd = load("structlodghealth_summary.json"),
      kw = load("india_summary.json"),
      mo = load("vigvym_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-45 + polish ejecutan sin error con stub DOM", true);
check("tira edición CLXXXXV-CLXXXXVIII con cifras",
  els["strip-pcenonprofit"].textContent.includes(fmt(pf.current.final_pce_pct, 1)) &&
  els["strip-structlodghealth"].textContent.includes(fmt(hd.current.health_pair_pct, 1)) &&
  els["strip-india"].textContent.includes(fmt(kw.current.inda.cagr_pct, 1)) &&
  els["strip-vigvym"].textContent.includes(fmt(mo.current.vig.cagr_pct, 1)));
check("intro NPISH declara trimestral existente y cuota PCE",
  els["npf-intro"].innerHTML.includes(fmt(pf.current.final_pce_pct, 1)) &&
  els["npf-intro"].innerHTML.includes("trimestral") &&
  els["npf-intro"].innerHTML.includes("sí existe"));
check("intro alojamiento/salud declara anual y CLXXXIV/CLXXXVIII",
  els["slh-intro"].innerHTML.includes(fmt(hd.current.health_pair_pct, 1)) &&
  els["slh-intro"].innerHTML.includes("CLXXXIV") &&
  els["slh-intro"].innerHTML.includes("CLXXXVIII"));
check("intro INDA/INDY declara corr, comisiones y EEM",
  els["ind-intro"].innerHTML.includes(fmt(kw.current.corr_inda_indy, 2)) &&
  els["ind-intro"].innerHTML.includes("Comisiones") &&
  els["ind-intro"].innerHTML.includes("EEM"));
check("intro VIG/VYM declara comisiones, GFC y SCHD",
  els["vvy-intro"].innerHTML.includes(fmt(mo.current.vym.cagr_pct, 1)) &&
  els["vvy-intro"].innerHTML.includes("0,04") &&
  els["vvy-intro"].innerHTML.includes("GFC") &&
  els["vvy-intro"].innerHTML.includes("SCHD"));

/* JS == Python: bucket NPISH, bucket salud, mezclas */
const W45 = sandbox.FA_WAVE45;
let pfOk = true;
for (const g of pf.scenario_grid) {
  const r = W45.pceNonprofitRow(g.final_pce_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) pfOk = false;
}
check("bucket NPISH JS == Python (1,5..3%)", pfOk);
let hdOk = true;
for (const g of hd.scenario_grid) {
  const r = W45.structLodgHealthRow(g.health_share_pct);
  if (Math.abs(r.recession_share_pct - g.recession_share_pct) > 0.001 ||
      r.bucket !== g.bucket) hdOk = false;
}
check("bucket salud JS == Python (45..82%)", hdOk);
let kwOk = true;
for (const g of kw.scenario_grid) {
  const r = W45.indiaRow(g.weight_inda_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) kwOk = false;
}
check("mezcla INDA/INDY JS == Python (0..100%)", kwOk);
let moOk = true;
for (const g of mo.scenario_grid) {
  const r = W45.vigVymRow(g.weight_vig_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) moOk = false;
}
check("mezcla VIG/VYM JS == Python (0..100%)", moOk);

const pfS = sandbox.PCENONPROFIT_DATA.series,
      hdS = sandbox.STRUCTLODGHEALTH_DATA.series,
      kwS = sandbox.INDIA_DATA.series,
      moS = sandbox.VIGVYM_DATA.series;
check("series ola 45 alineadas",
  pfS.finalpce.length === pfS.dates.length &&
  pfS.finalserv.length === pfS.dates.length &&
  pfS.receiptsgross.length === pfS.dates.length &&
  pfS.finalgross.length === pfS.dates.length &&
  hdS.health.length === hdS.dates.length &&
  hdS.lodging.length === hdS.dates.length &&
  hdS.healthtotal.length === hdS.dates.length &&
  hdS.pairtotal.length === hdS.dates.length &&
  kwS.inda.length === kwS.dates.length &&
  kwS.indy.length === kwS.dates.length &&
  kwS.spy.length === kwS.dates.length &&
  moS.vig.length === moS.dates.length &&
  moS.vym.length === moS.dates.length &&
  moS.spy.length === moS.dates.length);

try {
  els["npf-scenario"].value = "3";
  els["npf-scenario"]._ev.input();
  check("slider NPISH 3% reproduce rejilla Python",
    els["npf-readout"].textContent.includes(
      pf.scenario_grid[pf.scenario_grid.length - 1].bucket));
  els["slh-scenario"].value = "82";
  els["slh-scenario"]._ev.input();
  check("slider salud 82% reproduce bucket Python",
    els["slh-readout"].textContent.includes(
      hd.scenario_grid[hd.scenario_grid.length - 1].bucket));
  els["slh-scenario"].value = "68"; els["slh-scenario"]._ev.input();
  els["ind-scenario"].value = "100";
  els["ind-scenario"]._ev.input();
  check("slider INDA 100% reproduce mezcla Python",
    els["ind-readout"].textContent.includes(
      fmt(kw.scenario_grid[kw.scenario_grid.length - 1].cagr_pct, 1)));
  els["ind-scenario"].value = "50"; els["ind-scenario"]._ev.input();
  els["vvy-scenario"].value = "100";
  els["vvy-scenario"]._ev.input();
  check("slider VIG 100% reproduce mezcla Python",
    els["vvy-readout"].textContent.includes(
      fmt(mo.scenario_grid[mo.scenario_grid.length - 1].cagr_pct, 1)));
  els["vvy-scenario"].value = "50"; els["vvy-scenario"]._ev.input();
  els["npf-show-finalgross"].checked = false;
  els["npf-show-finalgross"]._ev.change();
  els["slh-show-pairtotal"].checked = false;
  els["slh-show-pairtotal"]._ev.change();
  els["ind-show-spy"].checked = false;
  els["ind-show-spy"]._ev.change();
  els["vvy-show-spy"].checked = false;
  els["vvy-show-spy"]._ev.change();
  els["npf-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["slh-chart"]._ev.mousemove({ clientX: 450 });
  els["ind-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["vvy-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 45 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLXXXXV-CLXXXXVIII + riesgos CLXXXXIX",
  ["CLXXXXV.", "CLXXXXVI.", "CLXXXXVII.", "CLXXXXVIII.", "CLXXXXIX."]
    .every(n => html.includes(n)));
check("takeaway visual + metodología plegable ola 45",
  (html.match(/class="takeaway"/g) || []).length >= 8 &&
  (html.match(/class="method"/g) || []).length >= 8);
check("polish41/42: tema, ticker, contadores, OG y footer fuentes",
  html.includes('id="theme-toggle"') && html.includes('id="motion-toggle"') &&
  html.includes('id="ticker-track"') && html.includes('id="live-counters"') &&
  html.includes('property="og:title"') && html.includes("Fuentes: FRED"));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 42 en CSS", css.includes("ola 45") && css.includes("polish 42") && css.includes('data-theme="dark"') && css.includes("ticker-move") && css.includes("section-link") && !css.includes("linear-gradient"));
check("scripts defer ola 45 + polish42",
  ["pcenonprofit-data.js", "structlodghealth-data.js",
   "india-data.js", "vigvym-data.js", "wave45.js", "polish42.js"]
    .every(f => html.includes(f)));
check("tira >=164 entradas", (html.match(/id="strip-/g) || []).length >= 164);
const P41 = sandbox.FA_POLISH41;
check("polish41 buildCsv exacto",
  P41 && P41.buildCsv(["2025", "2026"],
    [{ label: "A", data: [1.5, null] }, { label: "B", data: [2, 3] }]) ===
    "fecha,A,B\n2025,1.5,2\n2026,,3\n");
check("polish41 ticker filtra vacíos y count-up exacto al final",
  P41.tickerItems(["—", " INDA 6,0% ", ""]).length === 1 &&
  P41.countUpValue(0, 100, 1) === 100 && P41.countUpValue(0, 100, 0) === 0);
const P42 = sandbox.FA_POLISH42;
check("polish42 helpers: hash, etiqueta y secciones nuevas",
  P42 && P42.sectionHash("vig-vym") === "#vig-vym" &&
  P42.copyLabel(true) === "Enlace copiado" &&
  P42.copyLabel(false) === "Copiar enlace" &&
  P42.isNewSection("india-inda-indy") &&
  !P42.isNewSection("riesgos") &&
  P42.NEW_IDS.length === 4);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 45: todo OK");
process.exit(failures ? 1 : 0);
