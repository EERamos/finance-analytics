"use strict";
/* Validación web ola 54 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-54 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 54 JS == Python.
   Uso: node tests/validate_wave54.js  (exit != 0 si algo falla) */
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
  "pceedu-data.js", "structminingmanuf-data.js",
  "australia-data.js", "peyvym-data.js",
  "pcehins-data.js", "structpowermanuf-data.js",
  "canada-data.js", "fvdvym-data.js",
  "pcehospitals-data.js", "structlodgmanuf-data.js",
  "taiwan-data.js", "reglvym-data.js",
  "pcephysicians-data.js", "structhealthmanuf-data.js",
  "mexico-data.js", "reglvym-data.js",
  "pcenursing-data.js", "structeducmanuf-data.js",
  "singapore-data.js", "smdvvym-data.js",
  "pcedental-data.js", "structeduccomm-data.js",
  "thailand-data.js", "sdogvym-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js", "wave44.js", "wave45.js", "wave46.js", "wave47.js", "wave48.js", "wave49.js", "wave50.js", "wave51.js", "wave52.js", "wave53.js", "wave54.js",
  "polish.js", "polish41.js", "polish42.js", "polish43.js", "polish44.js", "polish45.js", "polish46.js", "polish47.js", "polish48.js", "polish49.js", "polish50.js", "polish51.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const phy = load("pcedental_summary.json"),
      shm = load("structeduccomm_summary.json"),
      mx = load("thailand_summary.json"),
      rg = load("sdogvym_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-54 + polish ejecutan sin error con stub DOM", true);
check("tira edición CCXXXI-CCXXXIV con cifras",
  els["strip-pcedental"].textContent.includes(fmt(phy.current.since["2019"].price_share_log_pct, 0)) &&
  els["strip-structeduccomm"].textContent.includes(fmt(shm.current.comm_pair_pct, 0)) &&
  els["strip-thailand"].textContent.includes(fmt(mx.current.thd.cagr_pct, 1)) &&
  els["strip-sdogvym"].textContent.includes(fmt(rg.current.sdog.cagr_pct, 1)));
check("intro dental declara CCXXIII, trimestral y 2019",
  els["den-intro"].innerHTML.includes(fmt(phy.current.dent_pce_pct, 1)) &&
  els["den-intro"].innerHTML.includes("trimestral") &&
  els["den-intro"].innerHTML.includes("2019") &&
  els["den-intro"].innerHTML.includes("CCXXVII"));
check("intro educación/comercial declara par nuevo",
  els["sec-intro"].innerHTML.includes(fmt(shm.current.comm_pair_pct, 0)) &&
  els["sec-intro"].innerHTML.includes("CLXXXVIII") &&
  els["sec-intro"].innerHTML.includes("CLXXXIV"));
check("intro THD/ASEA declara corr, comisiones y CCXXIX",
  els["tha-intro"].innerHTML.includes(fmt(mx.current.corr_thd_asea, 2)) &&
  els["tha-intro"].innerHTML.includes("CCXXIX") &&
  els["tha-intro"].innerHTML.includes("Comisiones") &&
  els["tha-intro"].innerHTML.includes("ASEA"));
check("intro SDOG/VYM declara comisiones, sin GFC y SCHD",
  els["sdo-intro"].innerHTML.includes(fmt(rg.current.vym.cagr_pct, 1)) &&
  els["sdo-intro"].innerHTML.includes("0,36") &&
  els["sdo-intro"].innerHTML.includes("GFC") &&
  els["sdo-intro"].innerHTML.includes("SCHD"));

/* JS == Python: bucket precio, bucket manufactura, mezclas */
const W52 = sandbox.FA_WAVE54;
let phyOk = true;
for (const g of phy.scenario_grid) {
  const r = W52.dentalRow(g.price_yoy_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) phyOk = false;
}
check("bucket precio dental JS == Python (0..7%)", phyOk);
let shmOk = true;
for (const g of shm.scenario_grid) {
  const r = W52.educCommRow(g.comm_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) shmOk = false;
}
check("bucket comercial JS == Python (80..96%)", shmOk);
let mxOk = true;
for (const g of mx.scenario_grid) {
  const r = W52.thaRow(g.weight_thd_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) mxOk = false;
}
check("mezcla THD/ASEA JS == Python (0..100%)", mxOk);
let rgOk = true;
for (const g of rg.scenario_grid) {
  const r = W52.sdogVymRow(g.weight_sdog_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) rgOk = false;
}
check("mezcla SDOG/VYM JS == Python (0..100%)", rgOk);

const phyS = sandbox.PCEDENTAL_DATA.series,
      shmS = sandbox.STRUCTEDUCCOMM_DATA.series,
      mxS = sandbox.THAILAND_DATA.series,
      rgS = sandbox.SDOGVYM_DATA.series;
check("series ola 54 alineadas",
  phyS.nominal.length === phyS.dates.length &&
  phyS.price.length === phyS.dates.length &&
  phyS.qty.length === phyS.dates.length &&
  phyS.hospprice.length === phyS.dates.length &&
  shmS.comm.length === shmS.dates.length &&
  shmS.educ.length === shmS.dates.length &&
  shmS.commtotal.length === shmS.dates.length &&
  shmS.pairtotal.length === shmS.dates.length &&
  mxS.thd.length === mxS.dates.length &&
  mxS.asea.length === mxS.dates.length &&
  mxS.spy.length === mxS.dates.length &&
  rgS.sdog.length === rgS.dates.length &&
  rgS.vym.length === rgS.dates.length &&
  rgS.spy.length === rgS.dates.length);

try {
  els["den-scenario"].value = "3";
  els["den-scenario"]._ev.input();
  check("slider precio 3% reproduce rejilla Python",
    els["den-readout"].textContent.includes(phy.scenario_grid[2].bucket));
  els["sec-scenario"].value = "96";
  els["sec-scenario"]._ev.input();
  check("slider comercial 96% reproduce bucket Python",
    els["sec-readout"].textContent.includes(
      shm.scenario_grid[shm.scenario_grid.length - 1].bucket));
  els["sec-scenario"].value = "92"; els["sec-scenario"]._ev.input();
  els["tha-scenario"].value = "100";
  els["tha-scenario"]._ev.input();
  check("slider THD 100% reproduce mezcla Python",
    els["tha-readout"].textContent.includes(
      fmt(mx.scenario_grid[mx.scenario_grid.length - 1].cagr_pct, 1)));
  els["tha-scenario"].value = "50"; els["tha-scenario"]._ev.input();
  els["sdo-scenario"].value = "100";
  els["sdo-scenario"]._ev.input();
  check("slider SDOG 100% reproduce mezcla Python",
    els["sdo-readout"].textContent.includes(
      fmt(rg.scenario_grid[rg.scenario_grid.length - 1].cagr_pct, 1)));
  els["sdo-scenario"].value = "50"; els["sdo-scenario"]._ev.input();
  els["den-show-price"].checked = false;
  els["den-show-price"]._ev.change();
  els["sec-show-pairtotal"].checked = false;
  els["sec-show-pairtotal"]._ev.change();
  els["tha-show-spy"].checked = false;
  els["tha-show-spy"]._ev.change();
  els["sdo-show-spy"].checked = false;
  els["sdo-show-spy"]._ev.change();
  els["den-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["sec-chart"]._ev.mousemove({ clientX: 450 });
  els["tha-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["sdo-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 54 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CCXXXI-CCXXXIV + riesgos CCXXXV",
  ["CCXXXI.", "CCXXXII.", "CCXXXIII.", "CCXXXIV.", "CCXXXV."]
    .every(n => html.includes(n)));
check("takeaway visual + metodología plegable ola 54",
  (html.match(/class="takeaway"/g) || []).length >= 36 &&
  (html.match(/class="method"/g) || []).length >= 36);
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
check("polish 51 en CSS", css.includes("ola 54") && css.includes("polish 50") && css.includes('data-theme="dark"') && css.includes("strip-jump-new") && css.includes("section-link") && !css.includes("linear-gradient"));
check("scripts defer ola 54 + polish51",
  ["pcehospitals-data.js", "structlodgmanuf-data.js",
   "taiwan-data.js", "rdvyvym-data.js",
  "pcehospitals-data.js", "structlodgmanuf-data.js",
  "taiwan-data.js", "reglvym-data.js",
  "pcephysicians-data.js", "structhealthmanuf-data.js",
  "mexico-data.js", "reglvym-data.js", "wave52.js", "polish49.js",
  "pcenursing-data.js", "structeducmanuf-data.js",
  "singapore-data.js", "smdvvym-data.js",
  "pcedental-data.js", "structeduccomm-data.js",
  "thailand-data.js", "sdogvym-data.js", "wave54.js", "polish51.js"]
    .every(f => html.includes(f)));
check("tira >=200 entradas", (html.match(/id="strip-/g) || []).length >= 200);
check("rutas limpias /macro/ y /estrategias/ enlazadas sin romper anclas",
  html.includes('href="macro/"') && html.includes('href="estrategias/"') &&
  fs.existsSync(path.join(ROOT, "docs/macro/index.html")) &&
  fs.existsSync(path.join(ROOT, "docs/estrategias/index.html")));
const macroLanding = fs.readFileSync(path.join(ROOT, "docs/macro/index.html"), "utf8");
const stratLanding = fs.readFileSync(path.join(ROOT, "docs/estrategias/index.html"), "utf8");
check("landings enlazan a anclas vivas con disclaimer",
  macroLanding.includes('href="../#pce-dental-detalle"') &&
  macroLanding.includes("no asesoramiento") &&
  stratLanding.includes('href="../#sdog-vym"') &&
  stratLanding.includes("no asesoramiento"));
const P46 = sandbox.FA_POLISH46;
check("polish46 helpers siguen vivos",
  P46 && P46.isNewSection("pey-vym") && P46.NEW_IDS.length === 4);
const P47 = sandbox.FA_POLISH47;
check("polish47 helpers siguen vivos",
  P47 && P47.isNewSection("fvd-vym") && P47.NEW_IDS.length === 4);
const P48 = sandbox.FA_POLISH48;
check("polish48 helpers siguen vivos",
  P48 && P48.isNewSection("rdvy-vym") && P48.NEW_IDS.length === 4);
const P49 = sandbox.FA_POLISH49;
check("polish49 helpers siguen vivos",
  P49 && P49.isNewSection("regl-vym") && P49.NEW_IDS.length === 4);
const P50 = sandbox.FA_POLISH50;
check("polish50 helpers: normaliza, filtra, cuenta y salta",
  P50 && P50.normalizeText("Singapur  EWS") === "singapur  ews" &&
  P50.matchesQuery("CCXXIX · EWS vs ASEA Singapur", "singapur ews") &&
  !P50.matchesQuery("CCXXIX · EWS vs ASEA", "canada") &&
  P50.filterItems([{ id: "singapur-ews-asea", text: "Singapur EWS" },
                   { id: "regl-vym", text: "REGL VYM" }], "", true).length === 1 &&
  P50.countLabel(196, 196) === "196 secciones en la tira" &&
  P50.countLabel(4, 196) === "4 de 196 secciones" &&
  P50.isNewSection("smdv-vym") && !P50.isNewSection("regl-vym") &&
  P50.nextNewId("smdv-vym") === "pce-residencias-detalle" &&
  P50.prevNewId("pce-residencias-detalle") === "smdv-vym" &&
  P50.hasActiveFilter("ews", false) && !P50.hasActiveFilter("", false) &&
  P50.nextNewId(null) === "pce-residencias-detalle" &&
  P50.NEW_IDS.length === 4);

const P51 = sandbox.FA_POLISH51;
check("polish51 helpers: normaliza, filtra, cuenta y salta",
  P51 && P51.normalizeText("Tailandia  THD") === "tailandia  thd" &&
  P51.matchesQuery("CCXXXIII · THD vs ASEA Tailandia", "tailandia thd") &&
  !P51.matchesQuery("CCXXXIII · THD vs ASEA", "canada") &&
  P51.filterItems([{ id: "tailandia-thd-asea", text: "Tailandia THD" },
                   { id: "smdv-vym", text: "SMDV VYM" }], "", true).length === 1 &&
  P51.countLabel(200, 200) === "200 secciones en la tira" &&
  P51.countLabel(4, 200) === "4 de 200 secciones" &&
  P51.isNewSection("sdog-vym") && !P51.isNewSection("smdv-vym") &&
  P51.nextNewId("sdog-vym") === "pce-dental-detalle" &&
  P51.prevNewId("pce-dental-detalle") === "sdog-vym" &&
  P51.hasActiveFilter("thd", false) && !P51.hasActiveFilter("", false) &&
  P51.nextNewId(null) === "pce-dental-detalle" &&
  P51.NEW_IDS.length === 4);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 54: todo OK");
process.exit(failures ? 1 : 0);
