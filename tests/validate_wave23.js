"use strict";
/* Validación web ola 23 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-22 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 23 JS == Python.
   Uso: node tests/validate_wave22.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-23 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const cx = load("capex_summary.json"),
      pp = load("ppi_summary.json"),
      df = load("defense_summary.json"),
      lv = load("lowvol_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición XCIX-CII con cifras",
  els["strip-capex"].textContent.includes(fmt(cx.current.new_yoy_pct, 1)) &&
  els["strip-ppi"].textContent.includes(fmt(pp.current.ppiaco_yoy_pct, 1)) &&
  els["strip-defense"].textContent.includes(fmt(df.current.ita.cagr_pct, 1)) &&
  els["strip-lowvol"].textContent.includes(fmt(lv.current.usmv.vol_pct, 1)));
check("intro capex declara nominal y bolsa adelanta",
  els["cx-intro"].innerHTML.includes(fmt(cx.current.new_yoy_pct, 1)) &&
  els["cx-intro"].innerHTML.includes("adelanta"));
check("intro PPI declara brecha y OER ya cubierto",
  els["pp-intro"].innerHTML.includes(fmt(pp.current.gap_pp, 1)) &&
  els["pp-intro"].innerHTML.includes("LXVI"));
check("intro defensa declara beta plena",
  els["df-intro"].innerHTML.includes(fmt(df.current.beta_ita_spy, 2)) &&
  els["df-intro"].innerHTML.includes("beta plena"));
check("intro baja vol declara peaje en CAGR",
  els["lv-intro"].innerHTML.includes(fmt(lv.current.vol_ratio_usmv, 2)) &&
  els["lv-intro"].innerHTML.includes("pagando CAGR"));

/* JS == Python: régimen capex, bucket PPI, beta ITA, mezcla USMV */
const W23 = sandbox.FA_WAVE23;
let cxOk = true;
for (const g of cx.scenario_grid) {
  const r = W23.capexRow(g.new_yoy_pct);
  if (Math.abs(r.spy_fwd12_median_pct - g.spy_fwd12_median_pct) > 0.001 ||
      r.bucket !== g.bucket) cxOk = false;
}
check("régimen capex JS == Python (-15..15%)", cxOk);
let ppOk = true;
for (const g of pp.scenario_grid) {
  const r = W23.ppiRow(g.ppi_yoy_pct);
  if (Math.abs(r.cpi_fwd12_median_pct - g.cpi_fwd12_median_pct) > 0.001 ||
      r.bucket !== g.bucket) ppOk = false;
}
check("bucket PPI JS == Python (-5..15%)", ppOk);
let dfOk = true;
for (const g of df.scenario_grid) {
  const r = W23.defenseRow(g.d10_pp);
  if (Math.abs(r.ita_implied_beta_pct - g.ita_implied_beta_pct) > 0.001 ||
      Math.abs(r.xar_implied_beta_pct - g.xar_implied_beta_pct) > 0.001 ||
      Math.abs(r.ita_implied_roll_pct - g.ita_implied_roll_pct) > 0.001)
    dfOk = false;
}
check("beta ITA/XAR JS == Python (-1..1 pp)", dfOk);
let lvOk = true;
for (const g of lv.scenario_grid) {
  const r = W23.lowVolRow(g.weight_usmv_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) lvOk = false;
}
check("mezcla USMV/SPLV JS == Python (0..100%)", lvOk);

const cxS = sandbox.CAPEX_DATA.series,
      ppS = sandbox.PPI_DATA.series,
      dfS = sandbox.DEFENSE_DATA.series,
      lvS = sandbox.LOWVOL_DATA.series;
check("series ola 23 alineadas",
  cxS.new.length === cxS.dates.length &&
  cxS.ship.length === cxS.dates.length &&
  cxS.dg.length === cxS.dates.length &&
  ppS.ppi.length === ppS.dates.length &&
  ppS.cpi.length === ppS.dates.length &&
  ppS.core.length === ppS.dates.length &&
  dfS.ita.length === dfS.dates.length &&
  dfS.xar.length === dfS.dates.length &&
  dfS.spy.length === dfS.dates.length &&
  lvS.usmv.length === lvS.dates.length &&
  lvS.splv.length === lvS.dates.length &&
  lvS.spy.length === lvS.dates.length);

try {
  els["cx-scenario"].value = "15";
  els["cx-scenario"]._ev.input();
  check("slider capex 15% reproduce rejilla Python",
    els["cx-readout"].textContent.includes(
      cx.scenario_grid[cx.scenario_grid.length - 1].bucket));
  els["cx-scenario"].value = "10"; els["cx-scenario"]._ev.input();
  els["pp-scenario"].value = "15";
  els["pp-scenario"]._ev.input();
  check("slider PPI 15% reproduce bucket Python",
    els["pp-readout"].textContent.includes(
      pp.scenario_grid[pp.scenario_grid.length - 1].bucket));
  els["pp-scenario"].value = "10"; els["pp-scenario"]._ev.input();
  els["df-scenario"].value = "1";
  els["df-scenario"]._ev.input();
  check("slider 10a +1pp reproduce beta Python",
    els["df-readout"].textContent.includes(
      fmt(Math.abs(df.scenario_grid[df.scenario_grid.length - 1]
        .xar_implied_beta_pct), 1)));
  els["df-scenario"].value = "0.5"; els["df-scenario"]._ev.input();
  els["lv-scenario"].value = "100";
  els["lv-scenario"]._ev.input();
  check("slider USMV 100% reproduce mezcla Python",
    els["lv-readout"].textContent.includes(
      fmt(lv.scenario_grid[lv.scenario_grid.length - 1].cagr_pct, 1)));
  els["lv-scenario"].value = "50"; els["lv-scenario"]._ev.input();
  els["cx-show-dg"].checked = false;
  els["cx-show-dg"]._ev.change();
  els["pp-show-core"].checked = false;
  els["pp-show-core"]._ev.change();
  els["df-show-spy"].checked = false;
  els["df-show-spy"]._ev.change();
  els["lv-show-spy"].checked = false;
  els["lv-show-spy"]._ev.change();
  els["cx-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["pp-chart"]._ev.mousemove({ clientX: 450 });
  els["df-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["lv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 23 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XCIX-CII + riesgos CLI (renumerado ola 33)",
  ["XCIX.", "C.", "CI.", "CII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 20 en CSS", css.includes("ola 23") && css.includes("polish 20"));
check("scripts defer ola 23",
  ["capex-data.js", "ppi-data.js",
   "defense-data.js", "lowvol-data.js", "wave23.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 23: todo OK");
process.exit(failures ? 1 : 0);
