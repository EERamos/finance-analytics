"use strict";
/* Validación web ola 51 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-51 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 51 JS == Python.
   Uso: node tests/validate_wave51.js  (exit != 0 si algo falla) */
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
  "taiwan-data.js", "rdvyvym-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js", "wave44.js", "wave45.js", "wave46.js", "wave47.js", "wave48.js", "wave49.js", "wave50.js", "wave51.js",
  "polish.js", "polish41.js", "polish42.js", "polish43.js", "polish44.js", "polish45.js", "polish46.js", "polish47.js", "polish48.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const ho = load("pcehospitals_summary.json"),
      lm = load("structlodgmanuf_summary.json"),
      tw = load("taiwan_summary.json"),
      rv = load("rdvyvym_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-51 + polish ejecutan sin error con stub DOM", true);
check("tira edición CCXIX-CCXXII con cifras",
  els["strip-pcehospitals"].textContent.includes(fmt(ho.current.since["2019"].price_share_log_pct, 0)) &&
  els["strip-structlodgmanuf"].textContent.includes(fmt(lm.current.manuf_pair_pct, 0)) &&
  els["strip-taiwan"].textContent.includes(fmt(tw.current.ewt.cagr_pct, 1)) &&
  els["strip-rdvyvym"].textContent.includes(fmt(rv.current.rdvy.cagr_pct, 1)));
check("intro hospitales declara CLXXI, trimestral y 2019",
  els["hos-intro"].innerHTML.includes(fmt(ho.current.hosp_pce_pct, 1)) &&
  els["hos-intro"].innerHTML.includes("trimestral") &&
  els["hos-intro"].innerHTML.includes("2019") &&
  els["hos-intro"].innerHTML.includes("CLXXI"));
check("intro alojamiento/manufactura declara pivote CLXIV/CCVIII",
  els["ldm-intro"].innerHTML.includes(fmt(lm.current.manuf_pair_pct, 0)) &&
  els["ldm-intro"].innerHTML.includes("CLXIV") &&
  els["ldm-intro"].innerHTML.includes("CCVIII"));
check("intro EWT/FLTW declara corr, comisiones y EWJ",
  els["tai-intro"].innerHTML.includes(fmt(tw.current.corr_ewt_fltw, 2)) &&
  els["tai-intro"].innerHTML.includes("EWJ") &&
  els["tai-intro"].innerHTML.includes("Comisiones") &&
  els["tai-intro"].innerHTML.includes("FLTW"));
check("intro RDVY/VYM declara comisiones, sin GFC y SCHD",
  els["rdv-intro"].innerHTML.includes(fmt(rv.current.vym.cagr_pct, 1)) &&
  els["rdv-intro"].innerHTML.includes("0,47") &&
  els["rdv-intro"].innerHTML.includes("GFC") &&
  els["rdv-intro"].innerHTML.includes("SCHD"));

/* JS == Python: bucket precio, bucket manufactura, mezclas */
const W51 = sandbox.FA_WAVE51;
let hoOk = true;
for (const g of ho.scenario_grid) {
  const r = W51.hospitalsRow(g.price_yoy_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) hoOk = false;
}
check("bucket precio hospitales JS == Python (0..7%)", hoOk);
let lmOk = true;
for (const g of lm.scenario_grid) {
  const r = W51.lodgingManufRow(g.manuf_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) lmOk = false;
}
check("bucket manufactura JS == Python (50..90%)", lmOk);
let twOk = true;
for (const g of tw.scenario_grid) {
  const r = W51.taiRow(g.weight_ewt_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) twOk = false;
}
check("mezcla EWT/FLTW JS == Python (0..100%)", twOk);
let rvOk = true;
for (const g of rv.scenario_grid) {
  const r = W51.rdvyVymRow(g.weight_rdvy_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) rvOk = false;
}
check("mezcla RDVY/VYM JS == Python (0..100%)", rvOk);

const hoS = sandbox.PCEHOSPITALS_DATA.series,
      lmS = sandbox.STRUCTLODGMANUF_DATA.series,
      twS = sandbox.TAIWAN_DATA.series,
      rvS = sandbox.RDVYVYM_DATA.series;
check("series ola 51 alineadas",
  hoS.nominal.length === hoS.dates.length &&
  hoS.price.length === hoS.dates.length &&
  hoS.qty.length === hoS.dates.length &&
  hoS.physprice.length === hoS.dates.length &&
  lmS.manuf.length === lmS.dates.length &&
  lmS.lodging.length === lmS.dates.length &&
  lmS.manuftotal.length === lmS.dates.length &&
  lmS.pairtotal.length === lmS.dates.length &&
  twS.ewt.length === twS.dates.length &&
  twS.fltw.length === twS.dates.length &&
  twS.spy.length === twS.dates.length &&
  rvS.rdvy.length === rvS.dates.length &&
  rvS.vym.length === rvS.dates.length &&
  rvS.spy.length === rvS.dates.length);

try {
  els["hos-scenario"].value = "3";
  els["hos-scenario"]._ev.input();
  check("slider precio 3% reproduce rejilla Python",
    els["hos-readout"].textContent.includes(ho.scenario_grid[2].bucket));
  els["ldm-scenario"].value = "90";
  els["ldm-scenario"]._ev.input();
  check("slider manufactura 90% reproduce bucket Python",
    els["ldm-readout"].textContent.includes(
      lm.scenario_grid[lm.scenario_grid.length - 1].bucket));
  els["ldm-scenario"].value = "87"; els["ldm-scenario"]._ev.input();
  els["tai-scenario"].value = "100";
  els["tai-scenario"]._ev.input();
  check("slider EWT 100% reproduce mezcla Python",
    els["tai-readout"].textContent.includes(
      fmt(tw.scenario_grid[tw.scenario_grid.length - 1].cagr_pct, 1)));
  els["tai-scenario"].value = "50"; els["tai-scenario"]._ev.input();
  els["rdv-scenario"].value = "100";
  els["rdv-scenario"]._ev.input();
  check("slider RDVY 100% reproduce mezcla Python",
    els["rdv-readout"].textContent.includes(
      fmt(rv.scenario_grid[rv.scenario_grid.length - 1].cagr_pct, 1)));
  els["rdv-scenario"].value = "50"; els["rdv-scenario"]._ev.input();
  els["hos-show-price"].checked = false;
  els["hos-show-price"]._ev.change();
  els["ldm-show-pairtotal"].checked = false;
  els["ldm-show-pairtotal"]._ev.change();
  els["tai-show-spy"].checked = false;
  els["tai-show-spy"]._ev.change();
  els["rdv-show-spy"].checked = false;
  els["rdv-show-spy"]._ev.change();
  els["hos-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["ldm-chart"]._ev.mousemove({ clientX: 450 });
  els["tai-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["rdv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 51 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CCXIX-CCXXII + riesgos CCXXIII",
  ["CCXIX.", "CCXX.", "CCXXI.", "CCXXII.", "CCXXIII."]
    .every(n => html.includes(n)));
check("takeaway visual + metodología plegable ola 51",
  (html.match(/class="takeaway"/g) || []).length >= 24 &&
  (html.match(/class="method"/g) || []).length >= 24);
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
check("polish 48 en CSS", css.includes("ola 51") && css.includes("polish 48") && css.includes('data-theme="dark"') && css.includes("strip-jump-new") && css.includes("section-link") && !css.includes("linear-gradient"));
check("scripts defer ola 51 + polish48",
  ["pcehins-data.js", "structpowermanuf-data.js",
   "canada-data.js", "fvdvym-data.js",
  "pcehospitals-data.js", "structlodgmanuf-data.js",
  "taiwan-data.js", "rdvyvym-data.js", "wave51.js", "polish48.js"]
    .every(f => html.includes(f)));
check("tira >=188 entradas (la ola 52 amplía a 192)", (html.match(/id="strip-/g) || []).length >= 188);
check("rutas limpias /macro/ y /estrategias/ enlazadas sin romper anclas",
  html.includes('href="macro/"') && html.includes('href="estrategias/"') &&
  fs.existsSync(path.join(ROOT, "docs/macro/index.html")) &&
  fs.existsSync(path.join(ROOT, "docs/estrategias/index.html")));
const macroLanding = fs.readFileSync(path.join(ROOT, "docs/macro/index.html"), "utf8");
const stratLanding = fs.readFileSync(path.join(ROOT, "docs/estrategias/index.html"), "utf8");
check("landings enlazan a anclas vivas con disclaimer",
  macroLanding.includes('href="../#pce-hospitales-detalle"') &&
  macroLanding.includes("no asesoramiento") &&
  stratLanding.includes('href="../#rdvy-vym"') &&
  stratLanding.includes("no asesoramiento"));
const P46 = sandbox.FA_POLISH46;
check("polish46 helpers siguen vivos",
  P46 && P46.isNewSection("pey-vym") && P46.NEW_IDS.length === 4);
const P47 = sandbox.FA_POLISH47;
check("polish47 helpers siguen vivos",
  P47 && P47.isNewSection("fvd-vym") && P47.NEW_IDS.length === 4);
const P48 = sandbox.FA_POLISH48;
check("polish48 helpers: normaliza, filtra, cuenta y salta",
  P48 && P48.normalizeText("Taiwán  EWT") === "taiwan  ewt" &&
  P48.matchesQuery("CCXXI · EWT vs FLTW Taiwán", "taiwan ewt") &&
  !P48.matchesQuery("CCXXI · EWT vs FLTW", "canada") &&
  P48.filterItems([{ id: "taiwan-ewt-fltw", text: "Taiwán EWT" },
                   { id: "fvd-vym", text: "FVD VYM" }], "", true).length === 1 &&
  P48.countLabel(188, 188) === "188 secciones en la tira" &&
  P48.countLabel(4, 188) === "4 de 188 secciones" &&
  P48.isNewSection("rdvy-vym") && !P48.isNewSection("fvd-vym") &&
  P48.nextNewId("rdvy-vym") === "pce-hospitales-detalle" &&
  P48.prevNewId("pce-hospitales-detalle") === "rdvy-vym" &&
  P48.hasActiveFilter("ewt", false) && !P48.hasActiveFilter("", false) &&
  P48.nextNewId(null) === "pce-hospitales-detalle" &&
  P48.NEW_IDS.length === 4);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 51: todo OK");
process.exit(failures ? 1 : 0);
