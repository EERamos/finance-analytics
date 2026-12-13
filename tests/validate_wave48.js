"use strict";
/* Validación web ola 48 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-48 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 48 JS == Python.
   Uso: node tests/validate_wave48.js  (exit != 0 si algo falla) */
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
  "pcecomm-data.js", "structmanufcomm-data.js",
  "uk-data.js", "divvym-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js", "wave44.js", "wave45.js", "wave46.js", "wave47.js", "wave48.js",
  "polish.js", "polish41.js", "polish42.js", "polish43.js", "polish44.js", "polish45.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pc = load("pcecomm_summary.json"),
      sm = load("structmanufcomm_summary.json"),
      uk = load("uk_summary.json"),
      dv = load("divvym_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-48 + polish ejecutan sin error con stub DOM", true);
check("tira edición CCVII-CCX con cifras",
  els["strip-pcecomm"].textContent.includes(fmt(pc.current.internet_comm_pct, 1)) &&
  els["strip-structmanufcomm"].textContent.includes(fmt(sm.current.comm_pair_pct, 1)) &&
  els["strip-uk"].textContent.includes(fmt(uk.current.ewu.cagr_pct, 1)) &&
  els["strip-divvym"].textContent.includes(fmt(dv.current.div.cagr_pct, 1)));
check("intro comunicación declara pivote FRED e internet 1987",
  els["pcd-intro"].innerHTML.includes(fmt(pc.current.internet_comm_pct, 1)) &&
  els["pcd-intro"].innerHTML.includes("trimestral") &&
  els["pcd-intro"].innerHTML.includes("1987"));
check("intro manufactura/comercial declara CLXIV y 1929",
  els["smc-intro"].innerHTML.includes(fmt(sm.current.comm_pair_pct, 0)) &&
  els["smc-intro"].innerHTML.includes("CLXIV") &&
  els["smc-intro"].innerHTML.includes("1929"));
check("intro EWU/FLGB declara pivote HEWU, corr y comisiones",
  els["ukf-intro"].innerHTML.includes(fmt(uk.current.corr_ewu_flgb, 2)) &&
  els["ukf-intro"].innerHTML.includes("HEWU") &&
  els["ukf-intro"].innerHTML.includes("Comisiones") &&
  els["ukf-intro"].innerHTML.includes("EWUS"));
check("intro DIV/VYM declara comisiones, GFC y SCHD",
  els["dvv-intro"].innerHTML.includes(fmt(dv.current.vym.cagr_pct, 1)) &&
  els["dvv-intro"].innerHTML.includes("0,45") &&
  els["dvv-intro"].innerHTML.includes("GFC") &&
  els["dvv-intro"].innerHTML.includes("SCHD"));

/* JS == Python: bucket internet, bucket comercial, mezclas */
const W48 = sandbox.FA_WAVE48;
let pcOk = true;
for (const g of pc.scenario_grid) {
  const r = W48.pceCommRow(g.internet_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) pcOk = false;
}
check("bucket internet JS == Python (0..40%)", pcOk);
let smOk = true;
for (const g of sm.scenario_grid) {
  const r = W48.structManufCommRow(g.comm_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) smOk = false;
}
check("bucket comercial JS == Python (35..70%)", smOk);
let ukOk = true;
for (const g of uk.scenario_grid) {
  const r = W48.ukRow(g.weight_ewu_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) ukOk = false;
}
check("mezcla EWU/FLGB JS == Python (0..100%)", ukOk);
let dvOk = true;
for (const g of dv.scenario_grid) {
  const r = W48.divVymRow(g.weight_div_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) dvOk = false;
}
check("mezcla DIV/VYM JS == Python (0..100%)", dvOk);

const pcS = sandbox.PCECOMM_DATA.series,
      smS = sandbox.STRUCTMANUFCOMM_DATA.series,
      ukS = sandbox.UK_DATA.series,
      dvS = sandbox.DIVVYM_DATA.series;
check("series ola 48 alineadas",
  pcS.telecom.length === pcS.dates.length &&
  pcS.internet.length === pcS.dates.length &&
  pcS.postal.length === pcS.dates.length &&
  pcS.commother.length === pcS.dates.length &&
  smS.comm.length === smS.dates.length &&
  smS.manuf.length === smS.dates.length &&
  smS.commtotal.length === smS.dates.length &&
  smS.pairtotal.length === smS.dates.length &&
  ukS.ewu.length === ukS.dates.length &&
  ukS.flgb.length === ukS.dates.length &&
  ukS.spy.length === ukS.dates.length &&
  dvS.div.length === dvS.dates.length &&
  dvS.vym.length === dvS.dates.length &&
  dvS.spy.length === dvS.dates.length);

try {
  els["pcd-scenario"].value = "30";
  els["pcd-scenario"]._ev.input();
  check("slider internet 30% reproduce rejilla Python",
    els["pcd-readout"].textContent.includes(pc.scenario_grid[4].bucket));
  els["smc-scenario"].value = "70";
  els["smc-scenario"]._ev.input();
  check("slider comercial 70% reproduce bucket Python",
    els["smc-readout"].textContent.includes(
      sm.scenario_grid[sm.scenario_grid.length - 1].bucket));
  els["smc-scenario"].value = "58"; els["smc-scenario"]._ev.input();
  els["ukf-scenario"].value = "100";
  els["ukf-scenario"]._ev.input();
  check("slider EWU 100% reproduce mezcla Python",
    els["ukf-readout"].textContent.includes(
      fmt(uk.scenario_grid[uk.scenario_grid.length - 1].cagr_pct, 1)));
  els["ukf-scenario"].value = "50"; els["ukf-scenario"]._ev.input();
  els["dvv-scenario"].value = "100";
  els["dvv-scenario"]._ev.input();
  check("slider DIV 100% reproduce mezcla Python",
    els["dvv-readout"].textContent.includes(
      fmt(dv.scenario_grid[dv.scenario_grid.length - 1].cagr_pct, 1)));
  els["dvv-scenario"].value = "50"; els["dvv-scenario"]._ev.input();
  els["pcd-show-postal"].checked = false;
  els["pcd-show-postal"]._ev.change();
  els["smc-show-pairtotal"].checked = false;
  els["smc-show-pairtotal"]._ev.change();
  els["ukf-show-spy"].checked = false;
  els["ukf-show-spy"]._ev.change();
  els["dvv-show-spy"].checked = false;
  els["dvv-show-spy"]._ev.change();
  els["pcd-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["smc-chart"]._ev.mousemove({ clientX: 450 });
  els["ukf-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["dvv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 48 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CCVII-CCX + riesgos CCXI",
  ["CCVII.", "CCVIII.", "CCIX.", "CCX.", "CCXI."]
    .every(n => html.includes(n)));
check("takeaway visual + metodología plegable ola 48",
  (html.match(/class="takeaway"/g) || []).length >= 20 &&
  (html.match(/class="method"/g) || []).length >= 20);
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
check("polish 45 en CSS", css.includes("ola 48") && css.includes("polish 45") && css.includes('data-theme="dark"') && css.includes("strip-jump-new") && css.includes("section-link") && !css.includes("linear-gradient"));
check("scripts defer ola 48 + polish45",
  ["pcecomm-data.js", "structmanufcomm-data.js",
   "uk-data.js", "divvym-data.js", "wave48.js", "polish45.js"]
    .every(f => html.includes(f)));
check("tira >=176 entradas (ola 49 amplía a 180)", (html.match(/id="strip-/g) || []).length >= 176);
check("rutas limpias /macro/ y /estrategias/ enlazadas sin romper anclas",
  html.includes('href="macro/"') && html.includes('href="estrategias/"') &&
  fs.existsSync(path.join(ROOT, "docs/macro/index.html")) &&
  fs.existsSync(path.join(ROOT, "docs/estrategias/index.html")));
const macroLanding = fs.readFileSync(path.join(ROOT, "docs/macro/index.html"), "utf8");
const stratLanding = fs.readFileSync(path.join(ROOT, "docs/estrategias/index.html"), "utf8");
check("landings enlazan a anclas vivas con disclaimer",
  macroLanding.includes('href="../#pce-comunicacion-detalle"') &&
  macroLanding.includes("no asesoramiento") &&
  stratLanding.includes('href="../#div-vym"') &&
  stratLanding.includes("no asesoramiento"));
const P44 = sandbox.FA_POLISH44;
check("polish44 helpers siguen vivos",
  P44 && P44.matchesQuery("CCV · EWG vs HEZU Alemania", "alemania ewg"));
const P45 = sandbox.FA_POLISH45;
check("polish45 helpers: normaliza, filtra, cuenta y salta",
  P45 && P45.normalizeText("Reino Unido  EWU") === "reino unido  ewu" &&
  P45.matchesQuery("CCIX · EWU vs FLGB Reino Unido", "reino ewu") &&
  !P45.matchesQuery("CCIX · EWU vs FLGB", "india") &&
  P45.filterItems([{ id: "reino-unido-ewu-flgb", text: "Reino Unido EWU" },
                   { id: "spyd-vym", text: "SPYD VYM" }], "", true).length === 1 &&
  P45.countLabel(176, 176) === "176 secciones en la tira" &&
  P45.countLabel(4, 176) === "4 de 176 secciones" &&
  P45.isNewSection("div-vym") && !P45.isNewSection("spyd-vym") &&
  P45.nextNewId("div-vym") === "pce-comunicacion-detalle" &&
  P45.prevNewId("pce-comunicacion-detalle") === "div-vym" &&
  P45.hasActiveFilter("ewu", false) && !P45.hasActiveFilter("", false) &&
  P45.nextNewId(null) === "pce-comunicacion-detalle" &&
  P45.NEW_IDS.length === 4);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 48: todo OK");
process.exit(failures ? 1 : 0);
