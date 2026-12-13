"use strict";
/* Validación web ola 21 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-20 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 21 JS == Python.
   Uso: node tests/validate_wave21.js  (exit != 0 si algo falla) */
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
  "intlyield-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-21 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const rp = load("retailpce_summary.json"),
      bc = load("bizconf_summary.json"),
      ut = load("utilities_summary.json"),
      iy = load("intlyield_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición LXXXIX-XCII con cifras",
  els["strip-retailpce"].textContent.includes(fmt(rp.current.control_3m_ann_pct, 1)) &&
  els["strip-bizconf"].textContent.includes(fmt(bc.current.philly, 0)) &&
  els["strip-utilities"].textContent.includes(fmt(Math.abs(ut.current.beta_xlu_10), 1)) &&
  els["strip-intlyield"].textContent.includes(fmt(iy.current.vymi_dist_yield_pct, 1)));
check("intro ventas/PCE declara control y servicios",
  els["rp-intro"].innerHTML.includes(fmt(rp.current.control_3m_ann_pct, 1)) &&
  els["rp-intro"].innerHTML.includes("servicios"));
check("intro confianza declara sin NFIB",
  els["bc-intro"].innerHTML.includes(fmt(bc.current.philly, 1)) &&
  els["bc-intro"].innerHTML.includes("NFIB"));
check("intro XLU declara beta y yield",
  els["ut-intro"].innerHTML.includes(fmt(ut.current.y10_pct, 2)) &&
  els["ut-intro"].innerHTML.includes("beta"));
check("intro VYMI declara yield y trampa",
  els["vd-intro"].innerHTML.includes(fmt(iy.current.vymi_dist_yield_pct, 1)) &&
  els["vd-intro"].innerHTML.includes("trampa"));

/* JS == Python: régimen control, bucket confianza, beta XLU, mezcla VYMI */
const W21 = sandbox.FA_WAVE21;
let rpOk = true;
for (const g of rp.scenario_grid) {
  const r = W21.retailRow(g.growth_pct);
  if (Math.abs(r.pce_real_fwd3_median_pct - g.pce_real_fwd3_median_pct) > 0.001 ||
      r.bucket !== g.bucket) rpOk = false;
}
check("régimen control JS == Python (-3..9%)", rpOk);
let bcOk = true;
for (const g of bc.scenario_grid) {
  const r = W21.bizConfRow(g.philly);
  if (Math.abs(r.indpro_fwd6_median_pct - g.indpro_fwd6_median_pct) > 0.001 ||
      r.bucket !== g.bucket) bcOk = false;
}
check("bucket confianza JS == Python (-20..35)", bcOk);
let utOk = true;
for (const g of ut.scenario_grid) {
  const r = W21.utilitiesRow(g.d10_pp);
  if (Math.abs(r.xlu_implied_beta_pct - g.xlu_implied_beta_pct) > 0.001 ||
      Math.abs(r.xlu_implied_roll_pct - g.xlu_implied_roll_pct) > 0.001)
    utOk = false;
}
check("beta XLU JS == Python (-1..1 pp)", utOk);
let iyOk = true;
for (const g of iy.scenario_grid) {
  const r = W21.intlYieldRow(g.weight_vymi_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) iyOk = false;
}
check("mezcla VYMI/VXUS JS == Python (0..100%)", iyOk);

const rpS = sandbox.RETAILPCE_DATA.series,
      bcS = sandbox.BIZCONF_DATA.series,
      utS = sandbox.UTILITIES_DATA.series,
      iyS = sandbox.INTLYIELD_DATA.series;
check("series ola 21 alineadas",
  rpS.ctrl.length === rpS.dates.length &&
  rpS.pce.length === rpS.dates.length &&
  rpS.real.length === rpS.dates.length &&
  bcS.philly.length === bcS.dates.length &&
  bcS.empire.length === bcS.dates.length &&
  utS.xlu.length === utS.dates.length &&
  utS.spy.length === utS.dates.length &&
  utS.tlt.length === utS.dates.length &&
  iyS.vymi.length === iyS.dates.length &&
  iyS.vxus.length === iyS.dates.length &&
  iyS.spy.length === iyS.dates.length);

try {
  els["rp-scenario"].value = "9";
  els["rp-scenario"]._ev.input();
  check("slider control +9% reproduce rejilla Python",
    els["rp-readout"].textContent.includes(
      rp.scenario_grid[rp.scenario_grid.length - 1].bucket));
  els["rp-scenario"].value = "4"; els["rp-scenario"]._ev.input();
  els["bc-scenario"].value = "35";
  els["bc-scenario"]._ev.input();
  check("slider Filadelfia 35 reproduce bucket Python",
    els["bc-readout"].textContent.includes(
      bc.scenario_grid[bc.scenario_grid.length - 1].bucket));
  els["bc-scenario"].value = "5"; els["bc-scenario"]._ev.input();
  els["ut-scenario"].value = "1";
  els["ut-scenario"]._ev.input();
  check("slider 10a +1pp reproduce beta Python",
    els["ut-readout"].textContent.includes(
      fmt(Math.abs(ut.scenario_grid[ut.scenario_grid.length - 1]
        .xlu_implied_beta_pct), 1)));
  els["ut-scenario"].value = "0.5"; els["ut-scenario"]._ev.input();
  els["vd-scenario"].value = "100";
  els["vd-scenario"]._ev.input();
  check("slider VYMI 100% reproduce mezcla Python",
    els["vd-readout"].textContent.includes(
      fmt(iy.scenario_grid[iy.scenario_grid.length - 1].cagr_pct, 1)));
  els["vd-scenario"].value = "50"; els["vd-scenario"]._ev.input();
  els["rp-show-real"].checked = false;
  els["rp-show-real"]._ev.change();
  els["bc-show-empire"].checked = false;
  els["bc-show-empire"]._ev.change();
  els["ut-show-tlt"].checked = false;
  els["ut-show-tlt"]._ev.change();
  els["vd-show-spy"].checked = false;
  els["vd-show-spy"]._ev.change();
  els["rp-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["bc-chart"]._ev.mousemove({ clientX: 450 });
  els["ut-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["vd-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 21 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones LXXXIX-XCII + riesgos CLI (renumerado ola 33)",
  ["LXXXIX.", "XC.", "XCI.", "XCII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 18 en CSS", css.includes("ola 21") && css.includes("polish 18"));
check("scripts defer ola 21",
  ["retailpce-data.js", "bizconf-data.js",
   "utilities-data.js", "intlyield-data.js", "wave21.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 21: todo OK");
process.exit(failures ? 1 : 0);
