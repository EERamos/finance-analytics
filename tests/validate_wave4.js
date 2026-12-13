"use strict";
/* Validación web ola 4 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-4 + polish) y comprueba cifras renderizadas
   == outputs/*.json y JS == Python (griegas y concentración).
   Uso: node tests/validate_wave4.js  (exit != 0 si algo falla) */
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
    documentElement: { scrollHeight: 5000 },
    getElementById: id => (els[id] = els[id] || makeEl(id)),
    createElement: tag => makeEl(tag),
    querySelector: () => makeEl("q"), querySelectorAll: () => [],
  },
  addEventListener() {},
};
sandbox.window = sandbox;
vm.createContext(sandbox);
for (const f of ["soxl-data.js", "sector-data.js", "drawdown-data.js",
                 "correlation-data.js", "vol-data.js", "dcf-data.js",
                 "vix-term-data.js", "kelly-data.js", "voltarget-data.js",
                 "greeks-data.js", "concentration-data.js",
                 "app.js", "risk.js", "wave3.js", "wave4.js", "polish.js"]) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}
check("olas 1-4 + polish ejecutan sin error con stub DOM", true);

const vt = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/voltarget_summary.json")));
const gk = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/greeks_summary.json")));
const cn = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/concentration_summary.json")));
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

const spy15 = vt.assets.SPY.rows.find(r => r.target_vol_pct === 15);
const sox50 = vt.assets.SOXL.rows.find(r => r.target_vol_pct === 50);
check("intro VT cita múltiplo SOXL VT50", els["vt-intro"].innerHTML.includes(fmt(sox50.final_multiple, 1)));
check("intro VT cita DD SPY VT15", els["vt-intro"].innerHTML.includes(fmt(spy15.max_drawdown_pct)));
check("intro VT declara sin look-ahead en facts", els["vt-facts"].textContent.includes("sin look-ahead"));
check("intro griegas cita precio call base", els["greeks-intro"].innerHTML.includes(fmt(gk.reference_at_defaults.call.price, 2)));
check("intro concentración cita efectivas preset",
  els["conc-intro"].innerHTML.includes(fmt(cn.reference.preset_ilustrativo.effective_n)));
check("readout concentración cita HHI 2602",
  els["conc-readout"].textContent.includes(fmt(cn.reference.preset_ilustrativo.hhi_10000, 0)));

/* JS == Python: griegas en todos los escenarios */
const { blackScholes, concentration } = sandbox.FA_WAVE4;
let maxDiff = 0;
for (const sc of gk.scenarios)
  for (const kind of ["call", "put"]) {
    const js = blackScholes(sc.spot, 100, sc.days / 365, sc.vol_pct / 100, 0.04, kind);
    for (const k of Object.keys(sc[kind]))
      maxDiff = Math.max(maxDiff, Math.abs(js[k] - sc[kind][k]));
  }
check("griegas JS == Python (27 escenarios ×2, dif < 1e-4)", maxDiff < 1e-4);

let concOk = true;
const cases = { preset_ilustrativo: [40, 25, 15, 10, 6, 4],
                equiponderada_6: [1, 1, 1, 1, 1, 1], una_sola: [100],
                dos_50_50: [50, 50], dominante_90: [90, 4, 3, 2, 1, 0] };
for (const [name, w] of Object.entries(cases)) {
  const js = concentration(w), py = cn.reference[name];
  for (const k of ["hhi", "effective_n", "top1_pct", "top3_pct", "entropy_norm"])
    if (Math.abs(js[k] - py[k]) > 1e-5) concOk = false;
}
check("concentración JS == Python (5 casos)", concOk);

/* series VT semanales */
for (const t of ["SPY", "SOXL"]) {
  const w = sandbox.VOLTARGET_DATA.weekly_series[t];
  check("VT " + t + " series longitudes/finitas",
    w.buy_hold.length === w.dates.length &&
    w.vol_target_mid.length === w.dates.length &&
    w.buy_hold.every(Number.isFinite) && w.vol_target_mid.every(Number.isFinite) &&
    w.weight_mid.every(v => v >= 0 && v <= 1));
}

/* interacción: segmento VT, put, sliders griegas y concentración */
try {
  els["vt-seg"].children[0]._ev.click();            // SPY
  check("VT segmento SPY actualiza nota", els["vt-note"].textContent.includes("SPY"));
  els["greeks-seg"].children[1]._ev.click();        // put
  check("griegas put precio base en readout/números",
    els["greeks-numbers"].innerHTML.includes(fmt(gk.reference_at_defaults.put.price, 2)));
  els["gk-vol"].value = "60"; els["gk-vol"]._ev.input();
  check("slider vol recalcula griegas", els["greeks-readout"].textContent.includes("Put"));
  els["conc-seg"].children[1]._ev.click();          // equiponderada
  check("concentración equiponderada efectivas 6",
    els["conc-numbers"].innerHTML.includes(fmt(6, 2)));
  els["conc-w-0"].value = "100"; els["conc-w-0"]._ev.input();
  check("slider concentración recalcula", els["conc-readout"].textContent.includes("HHI"));
  els["vt-chart"]._ev.mousemove({ clientX: 450 });
  els["vt-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  check("interacción ola 4 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

/* HTML: accesibilidad/polish presentes, sin gradientes morados */
const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("skip-link + main id", html.includes("skip-link") && html.includes('id="contenido"'));
check("scripts defer", (html.match(/<script defer/g) || []).length >= 15 &&
      !/<script src=/.test(html));
check("secciones XIII-XV + riesgos XVI",
  ["XIII.", "XIV.", "XV.", "XVI."].every(n => html.includes(n)));
check("disclaimer visible", html.includes("no es asesoramiento"));
check("reduced-motion + print en CSS",
  css.includes("prefers-reduced-motion") && css.includes("@media print"));
check("sin gradientes morados", !/purple|violet|linear-gradient/i.test(css));

console.log(failures ? failures + " FALLOS" : "Validación ola 4: todo OK");
process.exit(failures ? 1 : 0);
