"use strict";
/* Validación web ola 47 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-47 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 47 JS == Python.
   Uso: node tests/validate_wave47.js  (exit != 0 si algo falla) */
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
  "pcesocrel-data.js", "structofficehealth-data.js",
  "japan-data.js", "hdvvym-data.js",
  "pceprof-data.js", "structcommother-data.js",
  "germany-data.js", "spydvym-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js", "wave44.js", "wave45.js", "wave46.js", "wave47.js",
  "polish.js", "polish41.js", "polish42.js", "polish43.js", "polish44.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pp = load("pceprof_summary.json"),
      sc = load("structcommother_summary.json"),
      ge = load("germany_summary.json"),
      sv = load("spydvym_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-47 + polish ejecutan sin error con stub DOM", true);
check("tira edición CCIII-CCVI con cifras",
  els["strip-pceprof"].textContent.includes(fmt(pp.current.legal_prof_pct, 1)) &&
  els["strip-structcommother"].textContent.includes(fmt(sc.current.comm_pair_pct, 1)) &&
  els["strip-germany"].textContent.includes(fmt(ge.current.ewg.cagr_pct, 1)) &&
  els["strip-spydvym"].textContent.includes(fmt(sv.current.spyd.cagr_pct, 1)));
check("intro profesional declara pivote FRED y cuota legal",
  els["ppd-intro"].innerHTML.includes(fmt(pp.current.legal_prof_pct, 1)) &&
  els["ppd-intro"].innerHTML.includes("trimestral") &&
  els["ppd-intro"].innerHTML.includes("no existe en FRED"));
check("intro comercial/otras declara anual y CLXXVI",
  els["sco-intro"].innerHTML.includes(fmt(sc.current.comm_pair_pct, 0)) &&
  els["sco-intro"].innerHTML.includes("CLXXVI") &&
  els["sco-intro"].innerHTML.includes("1929"));
check("intro EWG/HEZU declara pivote HEWG, corr y comisiones",
  els["ger-intro"].innerHTML.includes(fmt(ge.current.corr_ewg_hezu, 2)) &&
  els["ger-intro"].innerHTML.includes("HEWG") &&
  els["ger-intro"].innerHTML.includes("Comisiones") &&
  els["ger-intro"].innerHTML.includes("EZU"));
check("intro SPYD/VYM declara comisiones, GFC y SCHD",
  els["spv-intro"].innerHTML.includes(fmt(sv.current.vym.cagr_pct, 1)) &&
  els["spv-intro"].innerHTML.includes("0,07") &&
  els["spv-intro"].innerHTML.includes("GFC") &&
  els["spv-intro"].innerHTML.includes("SCHD"));

/* JS == Python: bucket legal, bucket comercial, mezclas */
const W47 = sandbox.FA_WAVE47;
let ppOk = true;
for (const g of pp.scenario_grid) {
  const r = W47.pceProfRow(g.legal_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) ppOk = false;
}
check("bucket legal JS == Python (30..65%)", ppOk);
let scOk = true;
for (const g of sc.scenario_grid) {
  const r = W47.structCommOtherRow(g.comm_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) scOk = false;
}
check("bucket comercial JS == Python (35..70%)", scOk);
let geOk = true;
for (const g of ge.scenario_grid) {
  const r = W47.germanyRow(g.weight_ewg_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) geOk = false;
}
check("mezcla EWG/HEZU JS == Python (0..100%)", geOk);
let svOk = true;
for (const g of sv.scenario_grid) {
  const r = W47.spydVymRow(g.weight_spyd_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) svOk = false;
}
check("mezcla SPYD/VYM JS == Python (0..100%)", svOk);

const ppS = sandbox.PCEPROF_DATA.series,
      scS = sandbox.STRUCTCOMMOTHER_DATA.series,
      geS = sandbox.GERMANY_DATA.series,
      svS = sandbox.SPYDVYM_DATA.series;
check("series ola 47 alineadas",
  ppS.legal.length === ppS.dates.length &&
  ppS.acct.length === ppS.dates.length &&
  ppS.resid.length === ppS.dates.length &&
  ppS.profother.length === ppS.dates.length &&
  scS.comm.length === scS.dates.length &&
  scS.other.length === scS.dates.length &&
  scS.commtotal.length === scS.dates.length &&
  scS.pairtotal.length === scS.dates.length &&
  geS.ewg.length === geS.dates.length &&
  geS.hezu.length === geS.dates.length &&
  geS.spy.length === geS.dates.length &&
  svS.spyd.length === svS.dates.length &&
  svS.vym.length === svS.dates.length &&
  svS.spy.length === svS.dates.length);

try {
  els["ppd-scenario"].value = "45";
  els["ppd-scenario"]._ev.input();
  check("slider legal 45% reproduce rejilla Python",
    els["ppd-readout"].textContent.includes(pp.scenario_grid[2].bucket));
  els["sco-scenario"].value = "70";
  els["sco-scenario"]._ev.input();
  check("slider comercial 70% reproduce bucket Python",
    els["sco-readout"].textContent.includes(
      sc.scenario_grid[sc.scenario_grid.length - 1].bucket));
  els["sco-scenario"].value = "63"; els["sco-scenario"]._ev.input();
  els["ger-scenario"].value = "100";
  els["ger-scenario"]._ev.input();
  check("slider EWG 100% reproduce mezcla Python",
    els["ger-readout"].textContent.includes(
      fmt(ge.scenario_grid[ge.scenario_grid.length - 1].cagr_pct, 1)));
  els["ger-scenario"].value = "50"; els["ger-scenario"]._ev.input();
  els["spv-scenario"].value = "100";
  els["spv-scenario"]._ev.input();
  check("slider SPYD 100% reproduce mezcla Python",
    els["spv-readout"].textContent.includes(
      fmt(sv.scenario_grid[sv.scenario_grid.length - 1].cagr_pct, 1)));
  els["spv-scenario"].value = "50"; els["spv-scenario"]._ev.input();
  els["ppd-show-resid"].checked = false;
  els["ppd-show-resid"]._ev.change();
  els["sco-show-pairtotal"].checked = false;
  els["sco-show-pairtotal"]._ev.change();
  els["ger-show-spy"].checked = false;
  els["ger-show-spy"]._ev.change();
  els["spv-show-spy"].checked = false;
  els["spv-show-spy"]._ev.change();
  els["ppd-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["sco-chart"]._ev.mousemove({ clientX: 450 });
  els["ger-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["spv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 47 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CCIII-CCVI + riesgos CCVII",
  ["CCIII.", "CCIV.", "CCV.", "CCVI.", "CCVII."]
    .every(n => html.includes(n)));
check("takeaway visual + metodología plegable ola 47",
  (html.match(/class="takeaway"/g) || []).length >= 16 &&
  (html.match(/class="method"/g) || []).length >= 16);
check("polish41/42/43: tema, ticker, contadores, OG y footer fuentes",
  html.includes('id="theme-toggle"') && html.includes('id="motion-toggle"') &&
  html.includes('id="ticker-track"') && html.includes('id="live-counters"') &&
  html.includes('property="og:title"') && html.includes("Fuentes: FRED"));
check("disclaimer en español presente",
  html.includes("análisis y educación únicamente") &&
  html.includes("no es asesoramiento"));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 44 en CSS", css.includes("ola 47") && css.includes("polish 44") && css.includes('data-theme="dark"') && css.includes("strip-jump-new") && css.includes("section-link") && !css.includes("linear-gradient"));
check("scripts defer ola 47 + polish44",
  ["pceprof-data.js", "structcommother-data.js",
   "germany-data.js", "spydvym-data.js", "wave47.js", "polish44.js"]
    .every(f => html.includes(f)));
check("tira >=172 entradas (ola 48 amplía a 176)", (html.match(/id="strip-/g) || []).length >= 172);
const P43 = sandbox.FA_POLISH43;
check("polish43 helpers siguen vivos",
  P43 && P43.matchesQuery("CCI · EWJ vs DXJ Japón", "japon ewj"));
const P44 = sandbox.FA_POLISH44;
check("polish44 helpers: normaliza, filtra, cuenta y salta",
  P44 && P44.normalizeText("Alemania  EWG") === "alemania  ewg" &&
  P44.matchesQuery("CCV · EWG vs HEZU Alemania", "alemania ewg") &&
  !P44.matchesQuery("CCV · EWG vs HEZU", "india") &&
  P44.filterItems([{ id: "alemania-ewg-hezu", text: "Alemania EWG" },
                   { id: "hdv-vym", text: "HDV VYM" }], "", true).length === 1 &&
  P44.countLabel(172, 172) === "172 secciones en la tira" &&
  P44.countLabel(4, 172) === "4 de 172 secciones" &&
  P44.isNewSection("spyd-vym") && !P44.isNewSection("hdv-vym") &&
  P44.nextNewId("spyd-vym") === "pce-profesional-detalle" &&
  P44.nextNewId(null) === "pce-profesional-detalle" &&
  P44.NEW_IDS.length === 4);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 47: todo OK");
process.exit(failures ? 1 : 0);
