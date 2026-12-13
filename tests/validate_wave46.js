"use strict";
/* Validación web ola 46 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-46 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 46 JS == Python.
   Uso: node tests/validate_wave46.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js", "wave27.js", "wave28.js", "wave29.js", "wave30.js", "wave31.js", "wave32.js", "wave33.js", "wave34.js", "wave35.js", "wave40.js", "wave38.js", "wave39.js", "wave40.js", "wave41.js", "wave42.js", "wave43.js", "wave44.js", "wave45.js", "wave46.js",
  "polish.js", "polish41.js", "polish42.js", "polish43.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}






const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const ps = load("pcesocrel_summary.json"),
      so = load("structofficehealth_summary.json"),
      jp = load("japan_summary.json"),
      hv = load("hdvvym_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("olas 1-46 + polish ejecutan sin error con stub DOM", true);
check("tira edición CLXXXXIX-CCII con cifras",
  els["strip-pcesocrel"].textContent.includes(fmt(ps.current.soc_other_pct, 1)) &&
  els["strip-structofficehealth"].textContent.includes(fmt(so.current.health_pair_pct, 1)) &&
  els["strip-japan"].textContent.includes(fmt(jp.current.ewj.cagr_pct, 1)) &&
  els["strip-hdvvym"].textContent.includes(fmt(hv.current.hdv.cagr_pct, 1)));
check("intro social/religioso declara pivote FRED y cuota",
  els["psr-intro"].innerHTML.includes(fmt(ps.current.soc_other_pct, 1)) &&
  els["psr-intro"].innerHTML.includes("trimestral") &&
  els["psr-intro"].innerHTML.includes("no existe en FRED"));
check("intro oficina/salud declara anual y CLXXXIV/CLXXXXVI",
  els["soh-intro"].innerHTML.includes(fmt(so.current.office_pair_pct, 0)) &&
  els["soh-intro"].innerHTML.includes("CLXXXIV") &&
  els["soh-intro"].innerHTML.includes("CLXXXXVI"));
check("intro EWJ/DXJ declara corr, comisiones y EFA",
  els["jap-intro"].innerHTML.includes(fmt(jp.current.corr_ewj_dxj, 2)) &&
  els["jap-intro"].innerHTML.includes("Comisiones") &&
  els["jap-intro"].innerHTML.includes("EFA"));
check("intro HDV/VYM declara comisiones, GFC y SCHD",
  els["hvv-intro"].innerHTML.includes(fmt(hv.current.vym.cagr_pct, 1)) &&
  els["hvv-intro"].innerHTML.includes("0,08") &&
  els["hvv-intro"].innerHTML.includes("GFC") &&
  els["hvv-intro"].innerHTML.includes("SCHD"));

/* JS == Python: bucket social/religioso, bucket salud, mezclas */
const W46 = sandbox.FA_WAVE46;
let psOk = true;
for (const g of ps.scenario_grid) {
  const r = W46.pceSocRelRow(g.soc_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) psOk = false;
}
check("bucket social/religioso JS == Python (10..28%)", psOk);
let soOk = true;
for (const g of so.scenario_grid) {
  const r = W46.structOfficeHealthRow(g.health_share_pct);
  if (r.recession_share_pct !== g.recession_share_pct ||
      r.bucket !== g.bucket) soOk = false;
}
check("bucket salud JS == Python (25..65%)", soOk);
let jpOk = true;
for (const g of jp.scenario_grid) {
  const r = W46.japanRow(g.weight_ewj_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) jpOk = false;
}
check("mezcla EWJ/DXJ JS == Python (0..100%)", jpOk);
let hvOk = true;
for (const g of hv.scenario_grid) {
  const r = W46.hdvVymRow(g.weight_hdv_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) hvOk = false;
}
check("mezcla HDV/VYM JS == Python (0..100%)", hvOk);

const psS = sandbox.PCESOCREL_DATA.series,
      soS = sandbox.STRUCTOFFICEHEALTH_DATA.series,
      jpS = sandbox.JAPAN_DATA.series,
      hvS = sandbox.HDVVYM_DATA.series;
check("series ola 46 alineadas",
  psS.socother.length === psS.dates.length &&
  psS.socpce.length === psS.dates.length &&
  psS.relpair.length === psS.dates.length &&
  psS.sspair.length === psS.dates.length &&
  soS.office.length === soS.dates.length &&
  soS.health.length === soS.dates.length &&
  soS.healthtotal.length === soS.dates.length &&
  soS.pairtotal.length === soS.dates.length &&
  jpS.ewj.length === jpS.dates.length &&
  jpS.dxj.length === jpS.dates.length &&
  jpS.spy.length === jpS.dates.length &&
  hvS.hdv.length === hvS.dates.length &&
  hvS.vym.length === hvS.dates.length &&
  hvS.spy.length === hvS.dates.length);

try {
  els["psr-scenario"].value = "18";
  els["psr-scenario"]._ev.input();
  check("slider social/religioso 18% reproduce rejilla Python",
    els["psr-readout"].textContent.includes(ps.scenario_grid[2].bucket));
  els["soh-scenario"].value = "65";
  els["soh-scenario"]._ev.input();
  check("slider salud 65% reproduce bucket Python",
    els["soh-readout"].textContent.includes(
      so.scenario_grid[so.scenario_grid.length - 1].bucket));
  els["soh-scenario"].value = "36"; els["soh-scenario"]._ev.input();
  els["jap-scenario"].value = "100";
  els["jap-scenario"]._ev.input();
  check("slider EWJ 100% reproduce mezcla Python",
    els["jap-readout"].textContent.includes(
      fmt(jp.scenario_grid[jp.scenario_grid.length - 1].cagr_pct, 1)));
  els["jap-scenario"].value = "50"; els["jap-scenario"]._ev.input();
  els["hvv-scenario"].value = "100";
  els["hvv-scenario"]._ev.input();
  check("slider HDV 100% reproduce mezcla Python",
    els["hvv-readout"].textContent.includes(
      fmt(hv.scenario_grid[hv.scenario_grid.length - 1].cagr_pct, 1)));
  els["hvv-scenario"].value = "50"; els["hvv-scenario"]._ev.input();
  els["psr-show-sspair"].checked = false;
  els["psr-show-sspair"]._ev.change();
  els["soh-show-pairtotal"].checked = false;
  els["soh-show-pairtotal"]._ev.change();
  els["jap-show-spy"].checked = false;
  els["jap-show-spy"]._ev.change();
  els["hvv-show-spy"].checked = false;
  els["hvv-show-spy"]._ev.change();
  els["psr-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["soh-chart"]._ev.mousemove({ clientX: 450 });
  els["jap-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["hvv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 46 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CLXXXXIX-CCII + riesgos CCIII",
  ["CLXXXXIX.", "CC.", "CCI.", "CCII.", "CCIII."]
    .every(n => html.includes(n)));
check("takeaway visual + metodología plegable ola 46",
  (html.match(/class="takeaway"/g) || []).length >= 12 &&
  (html.match(/class="method"/g) || []).length >= 12);
check("polish41/42/43: tema, ticker, contadores, OG y footer fuentes",
  html.includes('id="theme-toggle"') && html.includes('id="motion-toggle"') &&
  html.includes('id="ticker-track"') && html.includes('id="live-counters"') &&
  html.includes('property="og:title"') && html.includes("Fuentes: FRED"));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 43 en CSS", css.includes("ola 46") && css.includes("polish 43") && css.includes('data-theme="dark"') && css.includes("strip-search") && css.includes("section-link") && !css.includes("linear-gradient"));
check("scripts defer ola 46 + polish43",
  ["pcesocrel-data.js", "structofficehealth-data.js",
   "japan-data.js", "hdvvym-data.js", "wave46.js", "polish43.js"]
    .every(f => html.includes(f)));
check("tira >=168 entradas (ola 47 amplía a 172)", (html.match(/id="strip-/g) || []).length >= 168);
const P42 = sandbox.FA_POLISH42;
check("polish42 helpers siguen vivos",
  P42 && P42.sectionHash("hdv-vym") === "#hdv-vym" &&
  P42.copyLabel(true) === "Enlace copiado");
const P43 = sandbox.FA_POLISH43;
check("polish43 helpers: normaliza, filtra y cuenta",
  P43 && P43.normalizeText("Japón  EWJ") === "japon  ewj" &&
  P43.matchesQuery("CCI · EWJ vs DXJ Japón", "japon ewj") &&
  !P43.matchesQuery("CCI · EWJ vs DXJ", "india") &&
  P43.filterItems([{ id: "japon-ewj-dxj", text: "Japón EWJ" },
                   { id: "vig-vym", text: "VIG VYM" }], "", true).length === 1 &&
  P43.countLabel(168, 168) === "168 secciones en la tira" &&
  P43.countLabel(4, 168) === "4 de 168 secciones" &&
  P43.isNewSection("hdv-vym") && !P43.isNewSection("vig-vym") &&
  P43.NEW_IDS.length === 4);

console.log(failures ? `\n${failures} FALLOS` : "\nValidación ola 46: todo OK");
process.exit(failures ? 1 : 0);
