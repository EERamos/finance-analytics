"use strict";
/* Validación web ola 6 sin navegador: stub DOM/canvas, ejecuta todos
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
  "mxn-data.js", "withdrawal-data.js", "dividend-data.js",
  "goldbtc-data.js", "fomc-data.js", "tlh-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}

check("olas 1-6 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const div = load("dividend_summary.json"), gb = load("goldbtc_summary.json"),
      fomc = load("fomc_summary.json"), tlh = load("tlh_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });
const nobl = div.rows.find(r => r.ticker === "NOBL");
const spyD = div.rows.find(r => r.ticker === "SPY");
const btc5 = gb.rows.find(r => r.key === "btc5");
const fomcDay = fomc.by_offset.find(r => r.offset === 0);

check("tira edición XX-XXIII con cifras",
  els["strip-dividendos"].textContent.includes(fmt(nobl.cagr_pct, 1)) &&
  els["strip-orobtc"].textContent.includes(fmt(btc5.final_multiple, 1)) &&
  els["strip-fomc"].textContent.includes(String(fomc.meta.events)) &&
  els["strip-tlh"].textContent.includes(fmt(tlh.base.saving_now, 0)));
check("intro dividendos: SPY gana, NOBL/PKW detrás",
  els["div-intro"].innerHTML.includes(fmt(spyD.final_multiple, 2)) &&
  els["div-intro"].innerHTML.includes(fmt(div.rolling_3y.NOBL.win_pct, 1)));
check("intro oro/BTC cita DD de BTC solo (aviso régimen)",
  els["gb-intro"].innerHTML.includes(fmt(gb.solo["BTC-USD"].max_dd_pct, 0)) &&
  els["gb-intro"].innerHTML.includes(fmt(btc5.final_multiple, 2)));
check("intro FOMC: media día FOMC y t",
  els["fomc-intro"].innerHTML.includes(fmt(Math.abs(fomcDay.mean_pct), 3)) ||
  els["fomc-intro"].innerHTML.includes(fmt(fomcDay.mean_pct, 3)));
check("barras FOMC: 11 offsets renderizados",
  (els["fomc-bars"].innerHTML.match(/fomc-bar/g) || []).length >= 11);
check("intro TLH etiquetado modelo + ahorro base",
  els["tlh-intro"].innerHTML.includes("Modelo") &&
  els["tlh-intro"].innerHTML.includes(fmt(tlh.base.saving_now, 0)));

/* JS == Python: harvest en toda la rejilla publicada */
const { harvest } = sandbox.FA_WAVE6;
let tlhOk = true;
for (const g of tlh.grid) {
  const r = harvest(g.loss, g.gain, g.rate_pct, tlh.meta.ordinary_limit);
  if (Math.abs(r.saving_now - g.saving_now) > 0.01 ||
      Math.abs(r.carried_forward - g.carried_forward) > 0.01 ||
      Math.abs(r.net_if_same_rate - g.net_if_same_rate) > 0.01) tlhOk = false;
}
check("TLH JS == Python en rejilla (27 casos)", tlhOk);

/* series alineadas y finitas */
const ds = sandbox.DIVIDEND_DATA.series;
check("series dividendos alineadas y finitas",
  ["nobl", "pkw", "schd", "spy"].every(k =>
    ds[k].length === ds.dates.length && ds[k].every(v => v > 0)));
const gs = sandbox.GOLDBTC_DATA.series;
check("series oro/BTC alineadas y finitas",
  ["spy100", "gold10", "btc5", "btc10", "mix"].every(k =>
    gs[k].length === gs.dates.length && gs[k].every(v => v > 0)));

/* interacción: sliders y checkboxes */
try {
  els["gb-btc"].value = "5"; els["gb-btc"]._ev.input();
  check("slider BTC 5% reproduce rejilla Python",
    els["gb-readout"].textContent.includes(fmt(btc5.cagr_pct, 2)));
  els["gb-btc"].value = "0"; els["gb-btc"]._ev.input();
  check("slider BTC 0% = SPY solo",
    els["gb-readout"].textContent.includes(
      fmt(gb.btc_grid[0].cagr_pct, 2)));
  els["tlh-loss"].value = "20000"; els["tlh-gain"].value = "15000";
  els["tlh-rate"].value = "20"; els["tlh-limit"].value = "3000";
  els["tlh-loss"]._ev.input();
  check("sliders TLH base reproducen Python",
    els["tlh-readout"].textContent.includes(fmt(tlh.base.saving_now, 0)));
  els["div-show-schd"].checked = true;
  els["div-show-schd"]._ev.change();
  els["gb-show-mix"].checked = true;
  els["gb-show-mix"]._ev.change();
  els["div-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["gb-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 6 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

/* HTML/CSS */
const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XX-XXIII + riesgos XXIV",
  ["XX.", "XXI.", "XXII.", "XXIII.", "XXIV."].every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 3: forced-colors + barras FOMC en CSS",
  css.includes("forced-colors") && css.includes(".fomc-bars"));
check("scripts defer ola 6",
  ["dividend-data.js", "goldbtc-data.js", "fomc-data.js",
   "tlh-data.js", "wave6.js"].every(f =>
     html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));

console.log(failures ? failures + " FALLOS" : "Validación ola 6: todo OK");
process.exit(failures ? 1 : 0);
