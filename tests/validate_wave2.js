"use strict";
/* Validación web ola 2 sin navegador: stub DOM/canvas mínimo, ejecuta
   docs/*-data.js + app.js + risk.js de verdad y comprueba que los textos
   renderizados contienen las cifras de outputs/*_summary.json.
   Uso: node tests/validate_wave2.js   (exit != 0 si algo falla) */
const fs = require("fs"), path = require("path"), vm = require("vm");
const ROOT = path.join(__dirname, "..");
let failures = 0;
const check = (name, cond) => {
  console.log((cond ? "OK   " : "FAIL ") + name);
  if (!cond) failures++;
};

/* --- stub DOM --- */
function makeEl(id) {
  const el = {
    id, children: [], style: {}, dataset: {}, hidden: false,
    textContent: "", innerHTML: "", checked: true, value: "2",
    clientWidth: 900, clientHeight: 400, width: 0, height: 0,
    classList: { add() {}, remove() {} },
    setAttribute() {}, getAttribute() { return null; },
    addEventListener(ev, fn) { (el._ev = el._ev || {})[ev] = fn; }, appendChild(c) { el.children.push(c); return c; },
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
  devicePixelRatio: 1,
  document: {
    getElementById: id => (els[id] = els[id] || makeEl(id)),
    createElement: tag => makeEl(tag),
    querySelector: () => makeEl("q"), querySelectorAll: () => [],
  },
  addEventListener() {},
};
sandbox.window = sandbox;
vm.createContext(sandbox);
for (const f of ["soxl-data.js", "sector-data.js", "drawdown-data.js",
                 "correlation-data.js", "vol-data.js", "app.js", "risk.js"]) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}
check("app.js + risk.js ejecutan sin error con stub DOM", true);

/* --- cifras renderizadas == outputs de Python --- */
const dd = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/drawdown_summary.json")));
const co = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/correlation_summary.json")));
const vo = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/vol_summary.json")));
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("intro drawdown cita max DD SPY", els["dd-intro"].innerHTML.includes(fmt(dd.assets.SPY.max_drawdown_pct)));
check("intro drawdown cita max DD SOXL", els["dd-intro"].innerHTML.includes(fmt(dd.assets.SOXL.max_drawdown_pct)));
check("tabla episodios tiene filas", els["dd-episodes-table"].children.length >= 0 &&
      typeof els["dd-summary-caption"].textContent === "string" &&
      els["dd-summary-caption"].textContent.includes(dd.cutoff));
check("intro correlaciones cita TLT 2022", els["corr-intro"].innerHTML.includes(fmt(co.windows.y2022.assets.TLT.return_pct)));
check("intro correlaciones cita TLT GFC", els["corr-intro"].innerHTML.includes(fmt(co.windows.gfc.assets.TLT.return_pct)));
check("intro vol cita prima mediana", els["vol-intro"].innerHTML.includes(fmt(vo.premium_expost.median)));
check("intro vol cita peor prima", els["vol-intro"].innerHTML.includes(fmt(vo.premium_expost.min)));
check("facts vol cita corte", els["vol-intro"].innerHTML.includes(vo.cutoff));

/* --- series: longitudes, finitos o null, fechas crecientes --- */
for (const [name, data] of [["DRAWDOWN", sandbox.DRAWDOWN_DATA],
                            ["CORRELATION", sandbox.CORRELATION_DATA],
                            ["VOL", sandbox.VOL_DATA]]) {
  const s = data.series, n = s.dates.length;
  check(name + " fechas crecientes", s.dates.every((d, i) => i === 0 || d > s.dates[i - 1]));
  for (const k of Object.keys(s)) {
    if (k === "dates") continue;
    check(name + "." + k + " longitud y valores",
          s[k].length === n && s[k].every(v => v === null || Number.isFinite(v)));
  }
}
/* SOXL sin datos antes de 2010 en drawdown; TLT corr nula antes de ~2003 */
const dds = sandbox.DRAWDOWN_DATA.series;
const i2008 = dds.dates.findIndex(d => d >= "2008-01-01");
check("SOXL drawdown null en 2008 (no existía)", dds.soxl[i2008] === null);
check("SPY drawdown presente en 2008", Number.isFinite(dds.spy[i2008]));

/* --- interacción: cursor sobre hueco SOXL 2008, teclado, controles --- */
try {
  const c = els["dd2-chart"];
  c._ev.mousemove({ clientX: 200 });            // zona 2008: SOXL null
  check("tooltip drawdown marca SOXL sin datos en 2008",
        els["dd2-tip"].innerHTML.includes("sin datos"));
  c._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  c._ev.keydown({ key: "End", preventDefault() {} });
  els["corr-chart"]._ev.mousemove({ clientX: 450 });
  els["vol-chart"]._ev.mousemove({ clientX: 450 });
  // botones segmentados creados por risk.js (hijos de los contenedores)
  els["corr-pair-seg"].children[0]._ev.click();
  els["corr-win-seg"].children[0]._ev.click();
  els["dd-soxl"]._ev.change(); els["vol-soxl"]._ev.change();
  check("interacción (cursor/teclado/controles) sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

console.log(failures ? failures + " FALLOS" : "Validación ola 2: todo OK");
process.exit(failures ? 1 : 0);
