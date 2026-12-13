"use strict";
/* Validación web ola 49 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-49 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 49 JS == Python.
   Uso: node tests/validate_wave49.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js", "wave44.js", "wave45.js", "wave46.js", "wave47.js", "wave48.js", "wave49.js",
  "polish.js", "polish41.js", "polish42.js", "polish43.js", "polish44.js", "polish45.js", "polish46.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pc = load("pceedu_summary.json"),
      sm = load("structminingmanuf_summary.json"),
      uk = load("australia_summary.json"),
      dv = load("peyvym_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-49 + polish ejecutan sin error con stub DOM", true);
check("tira edición CCXI-CCXIV con cifras",
  els["strip-pceedu"].textContent.includes(fmt(pc.current.higher_edu_pct, 1)) &&
  els["strip-structminingmanuf"].textContent.includes(fmt(sm.current.mining_pair_pct, 1)) &&
  els["strip-australia"].textContent.includes(fmt(uk.current.ewa.cagr_pct, 1)) &&
  els["strip-peyvym"].textContent.includes(fmt(dv.current.pey.cagr_pct, 1)));
check("intro educación declara pivote FRED y CLXXXXI",
  els["ped-intro"].innerHTML.includes(fmt(pc.current.higher_edu_pct, 1)) &&
  els["ped-intro"].innerHTML.includes("trimestral") &&
  els["ped-intro"].innerHTML.includes("CLXXXXI"));
check("intro minería/manufactura declara CLXXVI y 1929",
  els["smm-intro"].innerHTML.includes(fmt(sm.current.mining_pair_pct, 0)) &&
  els["smm-intro"].innerHTML.includes("CLXXVI") &&
  els["smm-intro"].innerHTML.includes("1929"));
check("intro EWA/FLAU declara pivote FLAX, corr y comisiones",
  els["aus-intro"].innerHTML.includes(fmt(uk.current.corr_ewa_flau, 2)) &&
  els["aus-intro"].innerHTML.includes("FLAX no es Australia") &&
  els["aus-intro"].innerHTML.includes("Comisiones") &&
  els["aus-intro"].innerHTML.includes("Asia ex Japan"));
check("intro PEY/VYM declara comisiones, GFC y SCHD",
  els["pyv-intro"].innerHTML.includes(fmt(dv.current.vym.cagr_pct, 1)) &&
  els["pyv-intro"].innerHTML.includes("0,68") &&
  els["pyv-intro"].innerHTML.includes("GFC") &&
  els["pyv-intro"].innerHTML.includes("SCHD"));

/* JS == Python: bucket superior, bucket minería, mezclas */
const W49 = sandbox.FA_WAVE49;
let pcOk = true;
for (const g of pc.scenario_grid) {
  const r = W49.pceEduRow(g.higher_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) pcOk = false;
}
check("bucket superior JS == Python (45..65%)", pcOk);
let smOk = true;
for (const g of sm.scenario_grid) {
  const r = W49.structMiningManufRow(g.mining_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) smOk = false;
}
check("bucket minería JS == Python (30..75%)", smOk);
let ukOk = true;
for (const g of uk.scenario_grid) {
  const r = W49.ausRow(g.weight_ewa_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) ukOk = false;
}
check("mezcla EWA/FLAU JS == Python (0..100%)", ukOk);
let dvOk = true;
for (const g of dv.scenario_grid) {
  const r = W49.peyVymRow(g.weight_pey_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) dvOk = false;
}
check("mezcla PEY/VYM JS == Python (0..100%)", dvOk);

const pcS = sandbox.PCEEDU_DATA.series,
      smS = sandbox.STRUCTMININGMANUF_DATA.series,
      ukS = sandbox.AUSTRALIA_DATA.series,
      dvS = sandbox.PEYVYM_DATA.series;
check("series ola 49 alineadas",
  pcS.higher.length === pcS.dates.length &&
  pcS.vocational.length === pcS.dates.length &&
  pcS.nursery.length === pcS.dates.length &&
  pcS.eduother.length === pcS.dates.length &&
  smS.mining.length === smS.dates.length &&
  smS.manuf.length === smS.dates.length &&
  smS.miningtotal.length === smS.dates.length &&
  smS.pairtotal.length === smS.dates.length &&
  ukS.ewa.length === ukS.dates.length &&
  ukS.flau.length === ukS.dates.length &&
  ukS.spy.length === ukS.dates.length &&
  dvS.pey.length === dvS.dates.length &&
  dvS.vym.length === dvS.dates.length &&
  dvS.spy.length === dvS.dates.length);

try {
  els["ped-scenario"].value = "60";
  els["ped-scenario"]._ev.input();
  check("slider superior 60% reproduce rejilla Python",
    els["ped-readout"].textContent.includes(pc.scenario_grid[4].bucket));
  els["smm-scenario"].value = "75";
  els["smm-scenario"]._ev.input();
  check("slider minería 75% reproduce bucket Python",
    els["smm-readout"].textContent.includes(
      sm.scenario_grid[sm.scenario_grid.length - 1].bucket));
  els["smm-scenario"].value = "31"; els["smm-scenario"]._ev.input();
  els["aus-scenario"].value = "100";
  els["aus-scenario"]._ev.input();
  check("slider EWA 100% reproduce mezcla Python",
    els["aus-readout"].textContent.includes(
      fmt(uk.scenario_grid[uk.scenario_grid.length - 1].cagr_pct, 1)));
  els["aus-scenario"].value = "50"; els["aus-scenario"]._ev.input();
  els["pyv-scenario"].value = "100";
  els["pyv-scenario"]._ev.input();
  check("slider PEY 100% reproduce mezcla Python",
    els["pyv-readout"].textContent.includes(
      fmt(dv.scenario_grid[dv.scenario_grid.length - 1].cagr_pct, 1)));
  els["pyv-scenario"].value = "50"; els["pyv-scenario"]._ev.input();
  els["ped-show-nursery"].checked = false;
  els["ped-show-nursery"]._ev.change();
  els["smm-show-pairtotal"].checked = false;
  els["smm-show-pairtotal"]._ev.change();
  els["aus-show-spy"].checked = false;
  els["aus-show-spy"]._ev.change();
  els["pyv-show-spy"].checked = false;
  els["pyv-show-spy"]._ev.change();
  els["ped-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["smm-chart"]._ev.mousemove({ clientX: 450 });
  els["aus-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["pyv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 49 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CCXI-CCXIV + riesgos CCXV",
  ["CCXI.", "CCXII.", "CCXIII.", "CCXIV.", "CCXV."]
    .every(n => html.includes(n)));
check("takeaway visual + metodología plegable ola 49",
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
check("polish 46 en CSS", css.includes("ola 49") && css.includes("polish 46") && css.includes('data-theme="dark"') && css.includes("strip-jump-new") && css.includes("section-link") && !css.includes("linear-gradient"));
check("scripts defer ola 49 + polish46",
  ["pceedu-data.js", "structminingmanuf-data.js",
   "australia-data.js", "peyvym-data.js", "wave49.js", "polish46.js"]
    .every(f => html.includes(f)));
check("tira >=180 entradas", (html.match(/id="strip-/g) || []).length >= 180);
check("rutas limpias /macro/ y /estrategias/ enlazadas sin romper anclas",
  html.includes('href="macro/"') && html.includes('href="estrategias/"') &&
  fs.existsSync(path.join(ROOT, "docs/macro/index.html")) &&
  fs.existsSync(path.join(ROOT, "docs/estrategias/index.html")));
const macroLanding = fs.readFileSync(path.join(ROOT, "docs/macro/index.html"), "utf8");
const stratLanding = fs.readFileSync(path.join(ROOT, "docs/estrategias/index.html"), "utf8");
check("landings enlazan a anclas vivas con disclaimer",
  macroLanding.includes('href="../#pce-educacion-detalle"') &&
  macroLanding.includes("no asesoramiento") &&
  stratLanding.includes('href="../#pey-vym"') &&
  stratLanding.includes("no asesoramiento"));
const P45 = sandbox.FA_POLISH45;
check("polish45 helpers siguen vivos",
  P45 && P45.matchesQuery("CCIX · EWU vs FLGB Reino Unido", "reino ewu"));
const P46 = sandbox.FA_POLISH46;
check("polish46 helpers: normaliza, filtra, cuenta y salta",
  P46 && P46.normalizeText("Australia  EWA") === "australia  ewa" &&
  P46.matchesQuery("CCXIII · EWA vs FLAU Australia", "australia ewa") &&
  !P46.matchesQuery("CCXIII · EWA vs FLAU", "india") &&
  P46.filterItems([{ id: "australia-ewa-flau", text: "Australia EWA" },
                   { id: "div-vym", text: "DIV VYM" }], "", true).length === 1 &&
  P46.countLabel(180, 180) === "180 secciones en la tira" &&
  P46.countLabel(4, 180) === "4 de 180 secciones" &&
  P46.isNewSection("pey-vym") && !P46.isNewSection("div-vym") &&
  P46.nextNewId("pey-vym") === "pce-educacion-detalle" &&
  P46.prevNewId("pce-educacion-detalle") === "pey-vym" &&
  P46.hasActiveFilter("ewa", false) && !P46.hasActiveFilter("", false) &&
  P46.nextNewId(null) === "pce-educacion-detalle" &&
  P46.NEW_IDS.length === 4);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 49: todo OK");
process.exit(failures ? 1 : 0);
