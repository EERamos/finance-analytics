"use strict";
/* Validación web ola 52 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-52 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 52 JS == Python.
   Uso: node tests/validate_wave52.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js", "wave44.js", "wave45.js", "wave46.js", "wave47.js", "wave48.js", "wave49.js", "wave50.js", "wave51.js", "wave52.js",
  "polish.js", "polish41.js", "polish42.js", "polish43.js", "polish44.js", "polish45.js", "polish46.js", "polish47.js", "polish48.js", "polish49.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const phy = load("pcephysicians_summary.json"),
      shm = load("structhealthmanuf_summary.json"),
      mx = load("mexico_summary.json"),
      rg = load("reglvym_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-52 + polish ejecutan sin error con stub DOM", true);
check("tira edición CCXXIII-CCXXVI con cifras",
  els["strip-pcephysicians"].textContent.includes(fmt(phy.current.since["2019"].price_share_log_pct, 0)) &&
  els["strip-structhealthmanuf"].textContent.includes(fmt(shm.current.manuf_pair_pct, 0)) &&
  els["strip-mexico"].textContent.includes(fmt(mx.current.eww.cagr_pct, 1)) &&
  els["strip-reglvym"].textContent.includes(fmt(rg.current.regl.cagr_pct, 1)));
check("intro médicos declara CCXIX, trimestral y 2019",
  els["phy-intro"].innerHTML.includes(fmt(phy.current.phys_pce_pct, 1)) &&
  els["phy-intro"].innerHTML.includes("trimestral") &&
  els["phy-intro"].innerHTML.includes("2019") &&
  els["phy-intro"].innerHTML.includes("CCXIX"));
check("intro salud/manufactura declara par nuevo",
  els["shm-intro"].innerHTML.includes(fmt(shm.current.manuf_pair_pct, 0)) &&
  els["shm-intro"].innerHTML.includes("CLXXXVIII") &&
  els["shm-intro"].innerHTML.includes("CLXXXXVI"));
check("intro EWW/FLMX declara corr, comisiones y pivote EWM Malasia",
  els["mex-intro"].innerHTML.includes(fmt(mx.current.corr_eww_flmx, 2)) &&
  els["mex-intro"].innerHTML.includes("Malasia") &&
  els["mex-intro"].innerHTML.includes("Comisiones") &&
  els["mex-intro"].innerHTML.includes("FLMX"));
check("intro REGL/VYM declara comisiones, sin GFC y SCHD",
  els["rgv-intro"].innerHTML.includes(fmt(rg.current.vym.cagr_pct, 1)) &&
  els["rgv-intro"].innerHTML.includes("0,40") &&
  els["rgv-intro"].innerHTML.includes("GFC") &&
  els["rgv-intro"].innerHTML.includes("SCHD"));

/* JS == Python: bucket precio, bucket manufactura, mezclas */
const W52 = sandbox.FA_WAVE52;
let phyOk = true;
for (const g of phy.scenario_grid) {
  const r = W52.physiciansRow(g.price_yoy_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) phyOk = false;
}
check("bucket precio médicos JS == Python (0..7%)", phyOk);
let shmOk = true;
for (const g of shm.scenario_grid) {
  const r = W52.healthManufRow(g.manuf_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) shmOk = false;
}
check("bucket manufactura JS == Python (50..90%)", shmOk);
let mxOk = true;
for (const g of mx.scenario_grid) {
  const r = W52.mexRow(g.weight_eww_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) mxOk = false;
}
check("mezcla EWW/FLMX JS == Python (0..100%)", mxOk);
let rgOk = true;
for (const g of rg.scenario_grid) {
  const r = W52.reglVymRow(g.weight_regl_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) rgOk = false;
}
check("mezcla REGL/VYM JS == Python (0..100%)", rgOk);

const phyS = sandbox.PCEPHYSICIANS_DATA.series,
      shmS = sandbox.STRUCTHEALTHMANUF_DATA.series,
      mxS = sandbox.MEXICO_DATA.series,
      rgS = sandbox.REGLVYM_DATA.series;
check("series ola 52 alineadas",
  phyS.nominal.length === phyS.dates.length &&
  phyS.price.length === phyS.dates.length &&
  phyS.qty.length === phyS.dates.length &&
  phyS.hospprice.length === phyS.dates.length &&
  shmS.manuf.length === shmS.dates.length &&
  shmS.health.length === shmS.dates.length &&
  shmS.manuftotal.length === shmS.dates.length &&
  shmS.pairtotal.length === shmS.dates.length &&
  mxS.eww.length === mxS.dates.length &&
  mxS.flmx.length === mxS.dates.length &&
  mxS.spy.length === mxS.dates.length &&
  rgS.regl.length === rgS.dates.length &&
  rgS.vym.length === rgS.dates.length &&
  rgS.spy.length === rgS.dates.length);

try {
  els["phy-scenario"].value = "3";
  els["phy-scenario"]._ev.input();
  check("slider precio 3% reproduce rejilla Python",
    els["phy-readout"].textContent.includes(phy.scenario_grid[2].bucket));
  els["shm-scenario"].value = "90";
  els["shm-scenario"]._ev.input();
  check("slider manufactura 90% reproduce bucket Python",
    els["shm-readout"].textContent.includes(
      shm.scenario_grid[shm.scenario_grid.length - 1].bucket));
  els["shm-scenario"].value = "87"; els["shm-scenario"]._ev.input();
  els["mex-scenario"].value = "100";
  els["mex-scenario"]._ev.input();
  check("slider EWW 100% reproduce mezcla Python",
    els["mex-readout"].textContent.includes(
      fmt(mx.scenario_grid[mx.scenario_grid.length - 1].cagr_pct, 1)));
  els["mex-scenario"].value = "50"; els["mex-scenario"]._ev.input();
  els["rgv-scenario"].value = "100";
  els["rgv-scenario"]._ev.input();
  check("slider REGL 100% reproduce mezcla Python",
    els["rgv-readout"].textContent.includes(
      fmt(rg.scenario_grid[rg.scenario_grid.length - 1].cagr_pct, 1)));
  els["rgv-scenario"].value = "50"; els["rgv-scenario"]._ev.input();
  els["phy-show-price"].checked = false;
  els["phy-show-price"]._ev.change();
  els["shm-show-pairtotal"].checked = false;
  els["shm-show-pairtotal"]._ev.change();
  els["mex-show-spy"].checked = false;
  els["mex-show-spy"]._ev.change();
  els["rgv-show-spy"].checked = false;
  els["rgv-show-spy"]._ev.change();
  els["phy-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["shm-chart"]._ev.mousemove({ clientX: 450 });
  els["mex-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["rgv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 52 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CCXXIII-CCXXVI + riesgos CCXXVII",
  ["CCXXIII.", "CCXXIV.", "CCXXV.", "CCXXVI.", "CCXXVII."]
    .every(n => html.includes(n)));
check("takeaway visual + metodología plegable ola 52",
  (html.match(/class="takeaway"/g) || []).length >= 28 &&
  (html.match(/class="method"/g) || []).length >= 28);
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
check("polish 49 en CSS", css.includes("ola 52") && css.includes("polish 49") && css.includes('data-theme="dark"') && css.includes("strip-jump-new") && css.includes("section-link") && !css.includes("linear-gradient"));
check("scripts defer ola 52 + polish49",
  ["pcehospitals-data.js", "structlodgmanuf-data.js",
   "taiwan-data.js", "rdvyvym-data.js",
  "pcehospitals-data.js", "structlodgmanuf-data.js",
  "taiwan-data.js", "reglvym-data.js",
  "pcephysicians-data.js", "structhealthmanuf-data.js",
  "mexico-data.js", "reglvym-data.js", "wave52.js", "polish49.js"]
    .every(f => html.includes(f)));
check("tira >=192 entradas", (html.match(/id="strip-/g) || []).length >= 192);
check("rutas limpias /macro/ y /estrategias/ enlazadas sin romper anclas",
  html.includes('href="macro/"') && html.includes('href="estrategias/"') &&
  fs.existsSync(path.join(ROOT, "docs/macro/index.html")) &&
  fs.existsSync(path.join(ROOT, "docs/estrategias/index.html")));
const macroLanding = fs.readFileSync(path.join(ROOT, "docs/macro/index.html"), "utf8");
const stratLanding = fs.readFileSync(path.join(ROOT, "docs/estrategias/index.html"), "utf8");
check("landings enlazan a anclas vivas con disclaimer",
  macroLanding.includes('href="../#pce-medicos-detalle"') &&
  macroLanding.includes("no asesoramiento") &&
  stratLanding.includes('href="../#regl-vym"') &&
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
check("polish49 helpers: normaliza, filtra, cuenta y salta",
  P49 && P49.normalizeText("México  EWW") === "mexico  eww" &&
  P49.matchesQuery("CCXXV · EWW vs FLMX México", "mexico eww") &&
  !P49.matchesQuery("CCXXV · EWW vs FLMX", "canada") &&
  P49.filterItems([{ id: "mexico-eww-flmx", text: "México EWW" },
                   { id: "rdvy-vym", text: "RDVY VYM" }], "", true).length === 1 &&
  P49.countLabel(192, 192) === "192 secciones en la tira" &&
  P49.countLabel(4, 192) === "4 de 192 secciones" &&
  P49.isNewSection("regl-vym") && !P49.isNewSection("rdvy-vym") &&
  P49.nextNewId("regl-vym") === "pce-medicos-detalle" &&
  P49.prevNewId("pce-medicos-detalle") === "regl-vym" &&
  P49.hasActiveFilter("eww", false) && !P49.hasActiveFilter("", false) &&
  P49.nextNewId(null) === "pce-medicos-detalle" &&
  P49.NEW_IDS.length === 4);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 52: todo OK");
process.exit(failures ? 1 : 0);
