"use strict";
/* Validación web ola 5 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-5 + polish) y comprueba cifras renderizadas
   == outputs/*.json y MC JS == Python (misma semilla).
   Uso: node tests/validate_wave5.js  (exit != 0 si algo falla) */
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
  "mxn-data.js", "withdrawal-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}
check("olas 1-5 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const mom = load("momentum_summary.json"), yld = load("yield_summary.json"),
      mxn = load("mxn_summary.json"), wd = load("withdrawal_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });
const momRow = mom.rows.find(r => r.key === "momentum_top3");
const ewRow = mom.rows.find(r => r.key === "equal_weight");

check("hero spark readout cita múltiplo momentum",
  els["hero-spark-readout"].textContent.includes(fmt(momRow.final_multiple, 2)));
check("tira edición: 4 novedades con cifras",
  els["strip-momentum"].textContent.includes(fmt(momRow.cagr_pct, 2)) &&
  els["strip-curva"].textContent.includes(fmt(yld.meta.current_spread_pp, 2)) &&
  els["strip-peso"].textContent.includes(fmt(mxn.meta.cagr_mxn_pct, 2)) &&
  els["strip-retiro"].textContent.includes(fmt(wd.base.success_pct)));
check("intro momentum: equiponderado gana tras costes",
  els["mom-intro"].innerHTML.includes(fmt(ewRow.final_multiple, 2)) &&
  els["mom-intro"].innerHTML.includes(fmt(momRow.turnover_per_year, 1)));
check("intro curva cita spread y % invertido",
  els["yc-intro"].innerHTML.includes(fmt(yld.meta.current_spread_pp, 2)) &&
  els["yc-intro"].innerHTML.includes(fmt(yld.meta.inverted_days_pct)));
check("readout curva = foto última sesión",
  els["yc-curve-readout"].textContent.includes(
    fmt(yld.meta.latest_yields["10 años"], 2)));
check("intro peso cita CAGR MXN y correlación",
  els["mxn-intro"].innerHTML.includes(fmt(mxn.meta.cagr_mxn_pct, 2)) &&
  els["mxn-intro"].innerHTML.includes(fmt(mxn.meta.corr_daily_asset_fx, 2)));
check("intro retiro etiquetado modelo + éxito base",
  els["wd-intro"].innerHTML.includes("Modelo") &&
  els["wd-intro"].innerHTML.includes(fmt(wd.base.success_pct)));

/* JS == Python: Monte Carlo con la misma semilla */
const { simulate } = sandbox.FA_WAVE5;
const jsBase = simulate(0.05, 0.15, 0.04, 30);
check("MC JS == Python base (éxito exacto)",
  Math.abs(jsBase.success_pct - wd.base.success_pct) < 0.051);
check("MC JS == Python mediana/p10 finales",
  Math.abs(jsBase.median_final - wd.base.median_final) < 0.6 &&
  Math.abs(jsBase.p10_final - wd.base.p10_final) < 0.6);
let gridOk = true;
for (const g of wd.withdrawal_grid) {
  const r = simulate(0.05, 0.15, g.withdrawal_rate_pct / 100, 30);
  if (Math.abs(r.success_pct - g.success_pct) > 0.051) gridOk = false;
}
check("MC JS == Python en rejilla de retiro (5 tasas)", gridOk);
check("abanico JS p50 final == Python",
  Math.abs(jsBase.fan.p50[30] - wd.base_fan.p50[30]) < 0.6);

/* series: longitudes y finitud */
const ms = sandbox.MOMENTUM_DATA.series;
check("series momentum alineadas y finitas",
  ["momentum", "spy", "equal_weight", "lowvol"].every(k =>
    ms[k].length === ms.dates.length && ms[k].every(Number.isFinite)));
const ys = sandbox.YIELD_DATA.series;
check("serie spread semanal finita, desde 1962",
  ys.spread_pp.length === ys.dates.length &&
  ys.spread_pp.every(Number.isFinite) && ys.dates[0].startsWith("1962"));
const xs = sandbox.MXN_DATA.series;
check("series MXN alineadas y positivas",
  xs.spy_usd.length === xs.dates.length &&
  xs.spy_mxn.every(v => v > 0) && xs.spy_usd.every(v => v > 0));

/* interacción: segmentos, checkboxes, sliders, teclado */
try {
  els["yc-seg"].children[2]._ev.click();           // inversión más profunda
  check("segmento curva cambia readout",
    els["yc-curve-readout"].textContent.includes("16") ||
    els["yc-curve-note"].textContent.includes("profunda"));
  els["mom-show-lowvol"].checked = true;
  els["mom-show-lowvol"]._ev.change();
  els["mxn-show-usd"].checked = false;
  els["mxn-show-usd"]._ev.change();
  els["wd-mu"].value = "5"; els["wd-sigma"].value = "15";
  els["wd-rate"].value = "4"; els["wd-years"].value = "30";
  els["wd-rate"]._ev.input();
  check("sliders retiro en valores base reproducen éxito Python",
    els["wd-readout"].textContent.includes(fmt(wd.base.success_pct)));
  els["wd-rate"].value = "5"; els["wd-rate"]._ev.input();
  check("subir retiro a 5% baja el éxito renderizado",
    els["wd-readout"].textContent.includes(
      fmt(wd.withdrawal_grid.find(g => g.withdrawal_rate_pct === 5).success_pct)));
  els["mom-chart"]._ev.mousemove({ clientX: 450 });
  els["mom-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["yc-spread-chart"]._ev.keydown({ key: "End", preventDefault() {} });
  check("interacción ola 5 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

/* HTML/CSS: estructura, a11y, sin duplicados */
const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XVI-XIX + riesgos XX",
  ["XVI.", "XVII.", "XVIII.", "XIX.", "XX."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
const labels = [...html.matchAll(/<label for="([^"]+)"/g)].map(m => m[1]);
check("labels con destino", labels.every(l => ids.includes(l)));
check("riesgos citan % invertido real",
  html.includes(fmt(yld.meta.inverted_days_pct) + "%"));
check("hero viz + tira + volver arriba en HTML/CSS",
  html.includes("hero-spark") && html.includes("edition-strip") &&
  html.includes("to-top") && css.includes(".edition-strip") &&
  css.includes(".to-top"));
check("sin gradientes morados", !/purple|violet|linear-gradient/i.test(css));
check("scripts defer ola 5",
  ["momentum-data.js", "yield-data.js", "mxn-data.js",
   "withdrawal-data.js", "wave5.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));

console.log(failures ? failures + " FALLOS" : "Validación ola 5: todo OK");
process.exit(failures ? 1 : 0);
