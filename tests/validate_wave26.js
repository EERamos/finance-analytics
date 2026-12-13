"use strict";
/* Validación web ola 26 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-25 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 26 JS == Python.
   Uso: node tests/validate_wave26.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js", "wave25.js", "wave26.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}




check("olas 1-26 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const iv = load("inventorygdp_summary.json"),
      du = load("durables_summary.json"),
      cl = load("cloud_summary.json"),
      eq = load("emquality_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CXIV-CXVII con cifras",
  els["strip-inventorygdp"].textContent.includes(fmt(Math.abs(iv.current.contrib_pp), 1)) &&
  els["strip-durables"].textContent.includes(fmt(du.current.share_pct, 1)) &&
  els["strip-cloud"].textContent.includes(fmt(cl.current.skyy.cagr_pct, 1)) &&
  els["strip-emquality"].textContent.includes(fmt(eq.current.qemm.cagr_pct, 1)));
check("intro inventarios declara flujo y LXXV",
  els["iv-intro"].innerHTML.includes(fmt(Math.abs(iv.current.corr_pp_gdp_growth), 2)) &&
  els["iv-intro"].innerHTML.includes("LXXV"));
check("intro duraderos declara cuota y LXXXIX",
  els["du-intro"].innerHTML.includes(fmt(du.current.share_pct, 1)) &&
  els["du-intro"].innerHTML.includes("LXXXIX"));
check("intro nube declara mismo riesgo y CXI",
  els["cl-intro"].innerHTML.includes(fmt(cl.current.corr_skyy_wcld, 2)) &&
  els["cl-intro"].innerHTML.includes("CXI"));
check("intro QEMM/DGRE declara distinto de EMLC LXXI y VYMI XCII",
  els["eq-intro"].innerHTML.includes(fmt(eq.current.dgre_dist_yield_pct, 1)) &&
  els["eq-intro"].innerHTML.includes("LXXI") &&
  els["eq-intro"].innerHTML.includes("XCII"));

/* JS == Python: bucket inventarios, bucket duraderos, mezclas */
const W26 = sandbox.FA_WAVE26;
let ivOk = true;
for (const g of iv.scenario_grid) {
  const r = W26.inventoryRow(g.contrib_pp);
  if (Math.abs(r.spy_fwd4_median_pct - g.spy_fwd4_median_pct) > 0.001 ||
      r.bucket !== g.bucket) ivOk = false;
}
check("bucket inventarios JS == Python (-2..2 pp)", ivOk);
let duOk = true;
for (const g of du.scenario_grid) {
  const r = W26.durablesRow(g.real_yoy_pct);
  if (Math.abs(r.spy_fwd12_median_pct - g.spy_fwd12_median_pct) > 0.001 ||
      r.bucket !== g.bucket) duOk = false;
}
check("bucket duraderos JS == Python (-15..15%)", duOk);
let clOk = true;
for (const g of cl.scenario_grid) {
  const r = W26.cloudRow(g.weight_skyy_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) clOk = false;
}
check("mezcla SKYY/WCLD JS == Python (0..100%)", clOk);
let eqOk = true;
for (const g of eq.scenario_grid) {
  const r = W26.emRow(g.weight_qemm_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) eqOk = false;
}
check("mezcla QEMM/DGRE JS == Python (0..100%)", eqOk);

const ivS = sandbox.INVENTORYGDP_DATA.series,
      duS = sandbox.DURABLES_DATA.series,
      clS = sandbox.CLOUD_DATA.series,
      eqS = sandbox.EMQUALITY_DATA.series;
check("series ola 26 alineadas",
  ivS.pp.length === ivS.dates.length &&
  ivS.pp4.length === ivS.dates.length &&
  duS.share.length === duS.dates.length &&
  duS.nondur.length === duS.dates.length &&
  duS.serv.length === duS.dates.length &&
  clS.skyy.length === clS.dates.length &&
  clS.wcld.length === clS.dates.length &&
  clS.qqq.length === clS.dates.length &&
  eqS.qemm.length === eqS.dates.length &&
  eqS.dgre.length === eqS.dates.length &&
  eqS.eem.length === eqS.dates.length);

try {
  els["iv-scenario"].value = "2";
  els["iv-scenario"]._ev.input();
  check("slider inventarios 2pp reproduce rejilla Python",
    els["iv-readout"].textContent.includes(
      iv.scenario_grid[iv.scenario_grid.length - 1].bucket));
  els["iv-scenario"].value = "0"; els["iv-scenario"]._ev.input();
  els["du-scenario"].value = "15";
  els["du-scenario"]._ev.input();
  check("slider duraderos 15% reproduce bucket Python",
    els["du-readout"].textContent.includes(
      du.scenario_grid[du.scenario_grid.length - 1].bucket));
  els["du-scenario"].value = "0"; els["du-scenario"]._ev.input();
  els["cl-scenario"].value = "100";
  els["cl-scenario"]._ev.input();
  check("slider SKYY 100% reproduce mezcla Python",
    els["cl-readout"].textContent.includes(
      fmt(cl.scenario_grid[cl.scenario_grid.length - 1].cagr_pct, 1)));
  els["cl-scenario"].value = "50"; els["cl-scenario"]._ev.input();
  els["eq-scenario"].value = "100";
  els["eq-scenario"]._ev.input();
  check("slider QEMM 100% reproduce mezcla Python",
    els["eq-readout"].textContent.includes(
      fmt(eq.scenario_grid[eq.scenario_grid.length - 1].cagr_pct, 1)));
  els["eq-scenario"].value = "50"; els["eq-scenario"]._ev.input();
  els["iv-show-pp4"].checked = false;
  els["iv-show-pp4"]._ev.change();
  els["du-show-serv"].checked = false;
  els["du-show-serv"]._ev.change();
  els["cl-show-qqq"].checked = false;
  els["cl-show-qqq"]._ev.change();
  els["eq-show-eem"].checked = false;
  els["eq-show-eem"]._ev.change();
  els["iv-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["du-chart"]._ev.mousemove({ clientX: 450 });
  els["cl-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["eq-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 26 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CXIV-CXVII + riesgos CLI (renumerado ola 33)",
  ["CXIV.", "CXV.", "CXVI.", "CXVII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 23 en CSS", css.includes("ola 26") && css.includes("polish 23"));
check("scripts defer ola 26",
  ["inventorygdp-data.js", "durables-data.js",
   "cloud-data.js", "emquality-data.js", "wave26.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 26: todo OK");
process.exit(failures ? 1 : 0);
