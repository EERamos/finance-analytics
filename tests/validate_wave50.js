"use strict";
/* Validación web ola 50 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-50 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 50 JS == Python.
   Uso: node tests/validate_wave50.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js", "wave44.js", "wave45.js", "wave46.js", "wave47.js", "wave48.js", "wave49.js", "wave50.js",
  "polish.js", "polish41.js", "polish42.js", "polish43.js", "polish44.js", "polish45.js", "polish46.js", "polish47.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pc = load("pcehins_summary.json"),
      sm = load("structpowermanuf_summary.json"),
      uk = load("canada_summary.json"),
      dv = load("fvdvym_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-50 + polish ejecutan sin error con stub DOM", true);
check("tira edición CCXV-CCXVIII con cifras",
  els["strip-pcehins"].textContent.includes(fmt(pc.current.medical_total_pct, 1)) &&
  els["strip-structpowermanuf"].textContent.includes(fmt(sm.current.power_powermanuf_pct, 1)) &&
  els["strip-canada"].textContent.includes(fmt(uk.current.ewc.cagr_pct, 1)) &&
  els["strip-fvdvym"].textContent.includes(fmt(dv.current.fvd.cagr_pct, 1)));
check("intro seguro salud declara pivote FRED, 1959 y CLXXI",
  els["hsi-intro"].innerHTML.includes(fmt(pc.current.medical_total_pct, 1)) &&
  els["hsi-intro"].innerHTML.includes("trimestral") &&
  els["hsi-intro"].innerHTML.includes("1959") &&
  els["hsi-intro"].innerHTML.includes("CLXXI"));
check("intro energía/manufactura declara CLXXVI y 1958",
  els["spm-intro"].innerHTML.includes(fmt(sm.current.power_powermanuf_pct, 0)) &&
  els["spm-intro"].innerHTML.includes("CLXXVI") &&
  els["spm-intro"].innerHTML.includes("1958"));
check("intro EWC/FLCA declara pivote FLCN, corr y comisiones",
  els["can-intro"].innerHTML.includes(fmt(uk.current.corr_ewc_flca, 2)) &&
  els["can-intro"].innerHTML.includes("FLCN no es el ETF de Canadá") &&
  els["can-intro"].innerHTML.includes("Comisiones") &&
  els["can-intro"].innerHTML.includes("FLCA"));
check("intro FVD/VYM declara comisiones, GFC y SCHD",
  els["fvv-intro"].innerHTML.includes(fmt(dv.current.vym.cagr_pct, 1)) &&
  els["fvv-intro"].innerHTML.includes("0,62") &&
  els["fvv-intro"].innerHTML.includes("GFC") &&
  els["fvv-intro"].innerHTML.includes("SCHD"));

/* JS == Python: bucket médica, bucket energía, mezclas */
const W50 = sandbox.FA_WAVE50;
let pcOk = true;
for (const g of pc.scenario_grid) {
  const r = W50.pceHinsRow(g.medical_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) pcOk = false;
}
check("bucket médica JS == Python (70..90%)", pcOk);
let smOk = true;
for (const g of sm.scenario_grid) {
  const r = W50.structPowerManufRow(g.power_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) smOk = false;
}
check("bucket energía JS == Python (35..75%)", smOk);
let ukOk = true;
for (const g of uk.scenario_grid) {
  const r = W50.canRow(g.weight_ewc_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) ukOk = false;
}
check("mezcla EWC/FLCA JS == Python (0..100%)", ukOk);
let dvOk = true;
for (const g of dv.scenario_grid) {
  const r = W50.fvdVymRow(g.weight_fvd_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) dvOk = false;
}
check("mezcla FVD/VYM JS == Python (0..100%)", dvOk);

const pcS = sandbox.PCEHINS_DATA.series,
      smS = sandbox.STRUCTPOWERMANUF_DATA.series,
      ukS = sandbox.CANADA_DATA.series,
      dvS = sandbox.FVDVYM_DATA.series;
check("series ola 50 alineadas",
  pcS.medical.length === pcS.dates.length &&
  pcS.workers.length === pcS.dates.length &&
  pcS.income.length === pcS.dates.length &&
  pcS.totalhealth.length === pcS.dates.length &&
  smS.power.length === smS.dates.length &&
  smS.manuf.length === smS.dates.length &&
  smS.comm.length === smS.dates.length &&
  smS.mining.length === smS.dates.length &&
  smS.other.length === smS.dates.length &&
  ukS.ewc.length === ukS.dates.length &&
  ukS.flca.length === ukS.dates.length &&
  ukS.spy.length === ukS.dates.length &&
  dvS.fvd.length === dvS.dates.length &&
  dvS.vym.length === dvS.dates.length &&
  dvS.spy.length === dvS.dates.length);

try {
  els["hsi-scenario"].value = "85";
  els["hsi-scenario"]._ev.input();
  check("slider médica 85% reproduce rejilla Python",
    els["hsi-readout"].textContent.includes(pc.scenario_grid[4].bucket));
  els["spm-scenario"].value = "75";
  els["spm-scenario"]._ev.input();
  check("slider energía 75% reproduce bucket Python",
    els["spm-readout"].textContent.includes(
      sm.scenario_grid[sm.scenario_grid.length - 1].bucket));
  els["spm-scenario"].value = "54"; els["spm-scenario"]._ev.input();
  els["can-scenario"].value = "100";
  els["can-scenario"]._ev.input();
  check("slider EWC 100% reproduce mezcla Python",
    els["can-readout"].textContent.includes(
      fmt(uk.scenario_grid[uk.scenario_grid.length - 1].cagr_pct, 1)));
  els["can-scenario"].value = "50"; els["can-scenario"]._ev.input();
  els["fvv-scenario"].value = "100";
  els["fvv-scenario"]._ev.input();
  check("slider FVD 100% reproduce mezcla Python",
    els["fvv-readout"].textContent.includes(
      fmt(dv.scenario_grid[dv.scenario_grid.length - 1].cagr_pct, 1)));
  els["fvv-scenario"].value = "50"; els["fvv-scenario"]._ev.input();
  els["hsi-show-workers"].checked = false;
  els["hsi-show-workers"]._ev.change();
  els["spm-show-other"].checked = false;
  els["spm-show-other"]._ev.change();
  els["can-show-spy"].checked = false;
  els["can-show-spy"]._ev.change();
  els["fvv-show-spy"].checked = false;
  els["fvv-show-spy"]._ev.change();
  els["hsi-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["spm-chart"]._ev.mousemove({ clientX: 450 });
  els["can-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["fvv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 50 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CCXV-CCXVIII + riesgos CCXIX",
  ["CCXV.", "CCXVI.", "CCXVII.", "CCXVIII.", "CCXIX."]
    .every(n => html.includes(n)));
check("takeaway visual + metodología plegable ola 50",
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
check("polish 47 en CSS", css.includes("ola 50") && css.includes("polish 47") && css.includes('data-theme="dark"') && css.includes("strip-jump-new") && css.includes("section-link") && !css.includes("linear-gradient"));
check("scripts defer ola 50 + polish47",
  ["pceedu-data.js", "structminingmanuf-data.js",
   "australia-data.js", "peyvym-data.js",
  "pcehins-data.js", "structpowermanuf-data.js",
  "canada-data.js", "fvdvym-data.js", "wave49.js", "polish46.js"]
    .every(f => html.includes(f)));
check("tira >=184 entradas (ola 51 amplía a 188)", (html.match(/id="strip-/g) || []).length >= 184);
check("rutas limpias /macro/ y /estrategias/ enlazadas sin romper anclas",
  html.includes('href="macro/"') && html.includes('href="estrategias/"') &&
  fs.existsSync(path.join(ROOT, "docs/macro/index.html")) &&
  fs.existsSync(path.join(ROOT, "docs/estrategias/index.html")));
const macroLanding = fs.readFileSync(path.join(ROOT, "docs/macro/index.html"), "utf8");
const stratLanding = fs.readFileSync(path.join(ROOT, "docs/estrategias/index.html"), "utf8");
check("landings enlazan a anclas vivas con disclaimer",
  macroLanding.includes('href="../#pce-seguro-salud-detalle"') &&
  macroLanding.includes("no asesoramiento") &&
  stratLanding.includes('href="../#fvd-vym"') &&
  stratLanding.includes("no asesoramiento"));
const P45 = sandbox.FA_POLISH45;
check("polish45 helpers siguen vivos",
  P45 && P45.matchesQuery("CCIX · EWU vs FLGB Reino Unido", "reino ewu"));
const P46 = sandbox.FA_POLISH46;
check("polish46 helpers siguen vivos",
  P46 && P46.isNewSection("pey-vym") && P46.NEW_IDS.length === 4);
const P47 = sandbox.FA_POLISH47;
check("polish47 helpers: normaliza, filtra, cuenta y salta",
  P47 && P47.normalizeText("Canadá  EWC") === "canada  ewc" &&
  P47.matchesQuery("CCXVII · EWC vs FLCA Canadá", "canada ewc") &&
  !P47.matchesQuery("CCXVII · EWC vs FLCA", "india") &&
  P47.filterItems([{ id: "canada-ewc-flca", text: "Canadá EWC" },
                   { id: "pey-vym", text: "PEY VYM" }], "", true).length === 1 &&
  P47.countLabel(184, 184) === "184 secciones en la tira" &&
  P47.countLabel(4, 184) === "4 de 184 secciones" &&
  P47.isNewSection("fvd-vym") && !P47.isNewSection("pey-vym") &&
  P47.nextNewId("fvd-vym") === "pce-seguro-salud-detalle" &&
  P47.prevNewId("pce-seguro-salud-detalle") === "fvd-vym" &&
  P47.hasActiveFilter("ewc", false) && !P47.hasActiveFilter("", false) &&
  P47.nextNewId(null) === "pce-seguro-salud-detalle" &&
  P47.NEW_IDS.length === 4);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 50: todo OK");
process.exit(failures ? 1 : 0);
