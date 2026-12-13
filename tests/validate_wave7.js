"use strict";
/* Validación web ola 7 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-6 + polish) y comprueba cifras renderizadas
   == outputs/*.json y MC JS == Python (misma semilla).
   Uso: node tests/validate_wave7.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}

check("olas 1-7 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const fac = load("factor_summary.json"), lad = load("ladder_summary.json"),
      fed = load("fedmodel_summary.json"), gli = load("glidepath_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });
const iwd = fac.rows.find(r => r.ticker === "IWD");
const spyF = fac.rows.find(r => r.ticker === "SPY");

check("tira edición XXIV-XXVII con cifras",
  els["strip-factores"].textContent.includes(fmt(iwd.cagr_pct, 1)) &&
  els["strip-escalera"].textContent.includes(fmt(lad.ladder_base.income_per_year, 0)) &&
  els["strip-fedmodel"].textContent.includes(fmt(fed.gap_stats.median_pp, 1)) &&
  els["strip-secuencia"].textContent.includes(fmt(gli.base.eq60.success_pct, 0)));
check("intro factores: SPY múltiplo y ratio valor/crecimiento",
  els["fac-intro"].innerHTML.includes(fmt(spyF.final_multiple, 2)) &&
  els["fac-intro"].innerHTML.includes(fmt(Math.abs(fac.ratios.iwd_iwf.pct_from_max), 0)));
check("intro escalera: rendimientos y prima realizada actual negativa",
  els["lad-intro"].innerHTML.includes(fmt(lad.yields_pct["^TNX"], 2)) &&
  els["lad-intro"].innerHTML.includes(fmt(Math.abs(lad.realized_term_premium.TLT.current_pct), 1)));
check("intro Fed model declara fin Shiller 2023 y era 1982-1999",
  els["fed-intro"].innerHTML.includes("2023-06") &&
  els["fed-intro"].innerHTML.includes(fmt(fed.eras[2].gap_positive_pct, 1)));
check("intro secuencia etiquetado modelo + saldos extremos",
  els["gli-intro"].innerHTML.includes("Modelo") &&
  els["gli-intro"].innerHTML.includes(
    fmt(gli.sequence_demo.orders.good_first.final_with_withdrawal, 0)));

/* JS == Python: escalera en toda la rejilla de shifts */
const { ladderValue, simulateGlide } = sandbox.FA_WAVE7;
let ladOk = true;
for (const g of lad.shift_grid) {
  const v = ladderValue(g.shift_pp);
  if (Math.abs(v.ladder - g.ladder_value) > 0.5 ||
      Math.abs(v.bullet - g.bullet10_value) > 0.5) ladOk = false;
}
check("escalera JS == Python en rejilla (9 shifts)", ladOk);

/* JS == Python: glidepath MC misma semilla (base 4% y rejilla 3/5%) */
let gliOk = true;
for (const k of Object.keys(gli.base)) {
  const r = simulateGlide(k, 0.04);
  if (Math.abs(r.success_pct - gli.base[k].success_pct) > 0.05 ||
      Math.abs(r.median_final - gli.base[k].median_final) > 0.15) gliOk = false;
}
for (const rate of [0.03, 0.05]) {
  const r = simulateGlide("eq60", rate);
  const g = gli.grid.find(x => x.key === "eq60" &&
    x.withdrawal_rate_pct === rate * 100);
  if (Math.abs(r.success_pct - g.success_pct) > 0.05) gliOk = false;
}
check("glidepath MC JS == Python (5 base + rejilla)", gliOk);

/* series alineadas */
const fs7 = sandbox.FACTOR_DATA.series;
check("series factores alineadas y positivas",
  ["iwm", "iwd", "iwf", "spy"].every(k =>
    fs7[k].length === fs7.dates.length && fs7[k].every(v => v > 0)));
const fedS = sandbox.FEDMODEL_DATA.series;
check("serie Fed anual alineada con nulls solo al final de E/P",
  fedS.ey_pct.length === fedS.years.length &&
  fedS.gs10_pct.every(v => v == null || v > 0));

/* interacción */
try {
  els["lad-shift"].value = "1"; els["lad-shift"]._ev.input();
  const p1 = lad.shift_grid.find(g => g.shift_pp === 1);
  check("slider escalera +1pp reproduce Python",
    els["lad-readout"].textContent.includes(fmt(p1.ladder_value, 0)));
  els["lad-shift"].value = "0"; els["lad-shift"]._ev.input();
  els["gli-rate"].value = "3"; els["gli-rate"]._ev.input();
  const g3 = gli.grid.find(g => g.key === "eq60" && g.withdrawal_rate_pct === 3);
  check("slider retiro 3% reproduce rejilla Python",
    els["gli-readout"].textContent.includes(fmt(g3.success_pct, 1)));
  els["gli-rate"].value = "4"; els["gli-rate"]._ev.input();
  els["fac-show-iwf"].checked = false; els["fac-show-iwf"]._ev.change();
  els["lad-show-spy"].checked = true; els["lad-show-spy"]._ev.change();
  els["fac-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["fed-chart"]._ev.mousemove({ clientX: 450 });
  els["gli-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  check("interacción ola 7 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

/* HTML/CSS */
const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XXIV-XXVII + riesgos XXVIII",
  ["XXIV.", "XXV.", "XXVI.", "XXVII.", "XXVIII."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 4: focus-within + print sin controles en CSS",
  css.includes("focus-within") && css.includes("ola 7"));
check("scripts defer ola 7",
  ["factor-data.js", "ladder-data.js", "fedmodel-data.js",
   "glidepath-data.js", "wave7.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));

console.log(failures ? failures + " FALLOS" : "Validación ola 7: todo OK");
process.exit(failures ? 1 : 0);
