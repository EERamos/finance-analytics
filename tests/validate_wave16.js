"use strict";
/* Validación web ola 16 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-15 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 16 JS == Python.
   Uso: node tests/validate_wave16.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-16 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const pr = load("productivity_summary.json"),
      lq = load("liquidity_summary.json"),
      af = load("affordability_summary.json"),
      iy = load("intlyields_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición LXIV-LXVII con cifras",
  els["strip-productivity"].textContent.includes(fmt(pr.current.ulc_yoy_pct, 1)) &&
  els["strip-liquidity"].textContent.includes(fmt(lq.current.walcl_trn, 1)) &&
  els["strip-affordability"].textContent.includes(fmt(af.current.ratio, 1)) &&
  els["strip-intlyields"].textContent.includes(fmt(iy.current.diff_jp.current, 1)));
check("intro productividad declara brecha y deflactor",
  els["prod-intro"].innerHTML.includes(fmt(pr.current.gap_ratio_now, 0)) &&
  els["prod-intro"].innerHTML.includes("deflactor"));
check("intro liquidez declara correlación forward honesta",
  els["liq-intro"].innerHTML.includes(fmt(lq.current.m2_yoy_pct, 1)) &&
  els["liq-intro"].innerHTML.includes("forward"));
check("intro asequibilidad declara ratio y brecha alquiler/OER",
  els["aff-intro"].innerHTML.includes(fmt(af.current.ratio, 1)) &&
  els["aff-intro"].innerHTML.includes("OER"));
check("intro rendimientos declara cobertura",
  els["iy-intro"].innerHTML.includes(fmt(iy.current.hedge_de.hedged_yield_pct, 1)) &&
  els["iy-intro"].innerHTML.includes("cubierto"));

/* JS == Python: identidad ULC, bucket M2, ratio precio/ingreso,
   rendimiento cubierto */
const W16 = sandbox.FA_WAVE16;
let prOk = true;
for (const g of pr.scenario_grid) {
  const r = W16.productivityRow(g.productivity_pct);
  if (Math.abs(r.implied_ulc_pct - g.implied_ulc_pct) > 0.001 ||
      r.bucket !== g.bucket) prOk = false;
}
check("identidad ULC JS == Python (0-4%)", prOk);
let lqOk = true;
for (const g of lq.scenario_grid) {
  const r = W16.liquidityRow(g.m2_yoy_pct);
  if (r.bucket !== g.bucket ||
      Math.abs(r.spy_fwd12_median_pct - g.spy_fwd12_median_pct) > 0.001)
    lqOk = false;
}
check("bucket M2 JS == Python (-5..25%)", lqOk);
let afOk = true;
for (const g of af.scenario_grid) {
  const r = W16.affordabilityRow(g.price_change_pct);
  if (Math.abs(r.new_ratio - g.new_ratio) > 0.001) afOk = false;
}
check("ratio precio/ingreso JS == Python (-20..20%)", afOk);
let iyOk = true;
for (const g of iy.scenario_grid) {
  const r = W16.intlRow(g.hedge_pickup_pp);
  if (Math.abs(r.de_hedged_yield_pct - g.de_hedged_yield_pct) > 0.001 ||
      Math.abs(r.jp_vs_us_pp - g.jp_vs_us_pp) > 0.001) iyOk = false;
}
check("rendimiento cubierto JS == Python (-2..4 pp)", iyOk);

const prS = sandbox.PRODUCTIVITY_DATA.series,
      lqS = sandbox.LIQUIDITY_DATA.series,
      afS = sandbox.AFFORDABILITY_DATA.series,
      iyS = sandbox.INTLYIELDS_DATA.series;
check("series ola 16 alineadas",
  prS.productivity.length === prS.dates.length &&
  prS.real_comp.length === prS.dates.length &&
  lqS.m2_yoy.length === lqS.dates.length &&
  lqS.walcl_yoy.length === lqS.dates.length &&
  afS.rent_yoy.length === afS.dates.length &&
  afS.oer_yoy.length === afS.dates.length &&
  iyS.us.length === iyS.dates.length &&
  iyS.de.length === iyS.dates.length &&
  iyS.jp.length === iyS.dates.length);

try {
  els["prod-scenario"].value = "4";
  els["prod-scenario"]._ev.input();
  check("slider productividad 4% reproduce rejilla Python",
    els["prod-readout"].textContent.includes(
      fmt(pr.scenario_grid[pr.scenario_grid.length - 1]
        .implied_ulc_pct, 1)));
  els["prod-scenario"].value = "2"; els["prod-scenario"]._ev.input();
  els["liq-scenario"].value = "25"; els["liq-scenario"]._ev.input();
  check("slider M2 25% reproduce bucket Python",
    els["liq-readout"].textContent.includes(
      lq.scenario_grid[lq.scenario_grid.length - 1].bucket));
  els["liq-scenario"].value = "5"; els["liq-scenario"]._ev.input();
  els["aff-scenario"].value = "-20"; els["aff-scenario"]._ev.input();
  check("slider precio -20% reproduce ratio Python",
    els["aff-readout"].textContent.includes(
      fmt(af.scenario_grid[0].new_ratio, 1)));
  els["aff-scenario"].value = "0"; els["aff-scenario"]._ev.input();
  els["iy-scenario"].value = "4"; els["iy-scenario"]._ev.input();
  check("slider pickup 4pp reproduce cubierto Python",
    els["iy-readout"].textContent.includes(
      fmt(iy.scenario_grid[iy.scenario_grid.length - 1]
        .de_hedged_yield_pct, 1)));
  els["iy-scenario"].value = "2"; els["iy-scenario"]._ev.input();
  els["prod-show-comp"].checked = false;
  els["prod-show-comp"]._ev.change();
  els["liq-show-walcl"].checked = false;
  els["liq-show-walcl"]._ev.change();
  els["aff-show-oer"].checked = false;
  els["aff-show-oer"]._ev.change();
  els["iy-show-jp"].checked = false; els["iy-show-jp"]._ev.change();
  els["prod-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["liq-chart"]._ev.mousemove({ clientX: 450 });
  els["aff-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["iy-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 16 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones LXIV-LXVII + riesgos CLI (renumerado ola 33)",
  ["LXIV.", "LXV.", "LXVI.", "LXVII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 13 en CSS", css.includes("ola 16") && css.includes("polish 13"));
check("scripts defer ola 16",
  ["productivity-data.js", "liquidity-data.js",
   "affordability-data.js", "intlyields-data.js", "wave16.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 16: todo OK");
process.exit(failures ? 1 : 0);
