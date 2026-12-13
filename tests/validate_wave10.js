"use strict";
/* Validación web ola 10 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-9 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 10 JS == Python.
   Uso: node tests/validate_wave10.js  (exit != 0 si algo falla) */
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
  "vrp-data.js", "convexity-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}


check("olas 1-10 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const infl = load("inflation_summary.json"),
      dxy = load("dollar_summary.json"),
      vrp = load("vrp_summary.json"),
      conv = load("convexity_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });
const h21 = vrp.horizons.find(h => h.horizon_sessions === 21);

check("tira edición XXXVI-XXXIX con cifras",
  els["strip-inflacion"].textContent.includes(fmt(infl.current.inflation_yoy_pct, 1)) &&
  els["strip-dolar"].textContent.includes(fmt(dxy.current.dxy, 1)) &&
  els["strip-vrp"].textContent.includes(fmt(vrp.current.vix, 1)) &&
  els["strip-convexidad"].textContent.includes(fmt(conv.curve.nominal[2].yield_pct, 2)));
check("intro inflación declara muestra corta >6% y sin setenta",
  els["infl-intro"].innerHTML.includes("setenta") &&
  els["infl-intro"].innerHTML.includes(fmt(infl.current.inflation_yoy_pct, 2)));
check("intro dólar distingue DXY de dólar amplio",
  els["dxy-intro"].innerHTML.includes("amplio") &&
  els["dxy-intro"].innerHTML.includes(fmt(dxy.current.dxy, 2)));
check("intro VRP con prima mediana y cola SVXY",
  els["vrp-intro"].innerHTML.includes(fmt(Math.abs(h21.premium_vol.median), 2)) &&
  els["vrp-intro"].innerHTML.includes("SVXY"));
check("intro convexidad etiqueta modelo",
  els["conv-intro"].innerHTML.includes("Modelo etiquetado") &&
  els["conv-intro"].innerHTML.includes(fmt(conv.curve.nominal[2].yield_pct, 2)));

/* JS == Python: escenarios inflación, dólar, VRP, convexidad */
const W10 = sandbox.FA_WAVE10;
let inflOk = true;
for (const g of infl.scenario_grid) {
  if (Math.abs(W10.inflRealFisher(g.inflation_pct) - g.real_fisher_pct) > 0.001)
    inflOk = false;
}
check("escenario inflación JS == Python (Fisher 0-10%)", inflOk);
let dxyOk = true;
for (const g of dxy.scenario_grid) {
  if (Math.abs(W10.dxyImpact(dxy.betas.EEM.beta_vs_dxy_monthly, g.shock_pct)
               - g.EEM) > 0.01) dxyOk = false;
}
check("escenario dólar JS == Python (beta EEM × shock)", dxyOk);
let vrpOk = true;
for (const g of vrp.scenario_grid) {
  if (Math.abs(W10.vrpPremium(g.rv_pct) - g.premium_vol_pp) > 0.001 ||
      Math.abs(W10.vrpVarPremium(g.rv_pct) - g.premium_var_pp2) > 0.11)
    vrpOk = false;
}
check("escenario VRP JS == Python (vol y varianza)", vrpOk);
const bond30 = conv.bonds.find(b => b.years === 30);
let convOk = true;
for (const g of conv.shock_grid) {
  const approx = W10.convApprox(bond30.modified_duration,
                                bond30.convexity, g.shock_bp, true);
  if (Math.abs(approx - g.durconv_30y_pct) > 0.001) convOk = false;
}
check("aproximación duración+convexidad JS == Python (30a)", convOk);

/* series alineadas */
const inflS = sandbox.INFLATION_DATA.series;
const dxyS = sandbox.DOLLAR_DATA.series;
const vrpS = sandbox.VRP_DATA.series;
const convS = sandbox.CONVEXITY_DATA.series;
check("series ola 10 alineadas",
  inflS.inflation.length === inflS.dates.length &&
  dxyS.dxy.length === dxyS.dxy_dates.length &&
  vrpS.vix.length === vrpS.dates.length &&
  convS.dgs10.length === convS.dates.length);

/* interacción */
try {
  els["infl-scenario"].value = "8"; els["infl-scenario"]._ev.input();
  const g8 = infl.scenario_grid.find(g => g.inflation_pct === 8);
  check("slider inflación 8% reproduce escenario Python",
    els["infl-readout"].textContent.includes(fmt(Math.abs(g8.real_fisher_pct), 2)));
  els["infl-scenario"].value = "4"; els["infl-scenario"]._ev.input();
  els["dxy-shock"].value = "-10"; els["dxy-shock"]._ev.input();
  const gm10 = dxy.scenario_grid.find(g => g.shock_pct === -10);
  check("slider DXY -10% reproduce impacto EEM Python",
    els["dxy-readout"].textContent.includes(fmt(gm10.EEM, 1)));
  els["dxy-shock"].value = "10"; els["dxy-shock"]._ev.input();
  els["vrp-rv"].value = "40"; els["vrp-rv"]._ev.input();
  const g40 = vrp.scenario_grid.find(g => g.rv_pct === 40);
  check("slider RV 40% reproduce prima Python",
    els["vrp-readout"].textContent.includes(fmt(Math.abs(g40.premium_vol_pp), 2)));
  els["vrp-rv"].value = "25"; els["vrp-rv"]._ev.input();
  els["conv-shock"].value = "-200"; els["conv-shock"]._ev.input();
  const gm200 = conv.shock_grid.find(g => g.shock_bp === -200);
  check("slider shock -200 pb reproduce exacto 30a Python",
    els["conv-readout"].textContent.includes(fmt(gm200.exact_30y_pct, 2)));
  els["conv-shock"].value = "100"; els["conv-shock"]._ev.input();
  els["infl-show-dbc"].checked = false; els["infl-show-dbc"]._ev.change();
  els["dxy-show-eem"].checked = true; els["dxy-show-eem"]._ev.change();
  els["vrp-show-prem"].checked = true; els["vrp-show-prem"]._ev.change();
  els["conv-show-real"].checked = false; els["conv-show-real"]._ev.change();
  els["infl-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["dxy-chart"]._ev.mousemove({ clientX: 450 });
  els["vrp-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["conv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 10 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

/* HTML/CSS */
const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XXXVI-XXXIX + riesgos XL",
  ["XXXVI.", "XXXVII.", "XXXVIII.", "XXXIX.", "XL."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 7 en CSS", css.includes("ola 10") && css.includes("polish 7"));
check("scripts defer ola 10",
  ["inflation-data.js", "dollar-data.js", "vrp-data.js",
   "convexity-data.js", "wave10.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));

console.log(failures ? failures + " FALLOS" : "Validación ola 10: todo OK");
process.exit(failures ? 1 : 0);
