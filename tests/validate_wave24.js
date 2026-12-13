"use strict";
/* Validación web ola 24 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-23 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 24 JS == Python.
   Uso: node tests/validate_wave24.js  (exit != 0 si algo falla) */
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
  "dgro-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js", "wave23.js", "wave24.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-24 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const tt = load("termstrade_summary.json"),
      au = load("autosales_summary.json"),
      sc = load("semiconductors_summary.json"),
      dg = load("dgro_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición CIV-CVII con cifras",
  els["strip-termstrade"].textContent.includes(fmt(Math.abs(tt.current.tot_yoy_pct), 1)) &&
  els["strip-autosales"].textContent.includes(fmt(au.current.total3_saar_m, 1)) &&
  els["strip-semiconductors"].textContent.includes(fmt(sc.current.smh.cagr_pct, 1)) &&
  els["strip-dgro"].textContent.includes(fmt(dg.current.dgro.cagr_pct, 1)));
check("intro términos declara cociente y LX",
  els["tt-intro"].innerHTML.includes(fmt(Math.abs(tt.current.tot_yoy_pct), 1)) &&
  els["tt-intro"].innerHTML.includes("LX"));
check("intro autos declara coincide y LXXXIX",
  els["au-intro"].innerHTML.includes(fmt(au.current.total3_saar_m, 1)) &&
  els["au-intro"].innerHTML.includes("LXXXIX"));
check("intro semiconductores declara beta concentrada",
  els["sc-intro"].innerHTML.includes(fmt(sc.current.corr_smh_soxx, 2)) &&
  els["sc-intro"].innerHTML.includes("beta concentrada"));
check("intro DGRO declara entrega y LXXXII",
  els["dg-intro"].innerHTML.includes(fmt(dg.current.dgro_dist_growth_pct, 1)) &&
  els["dg-intro"].innerHTML.includes("LXXXII"));

/* JS == Python: bucket términos, bucket autos, regresión SOXL, mezcla DGRO */
const W24 = sandbox.FA_WAVE24;
let ttOk = true;
for (const g of tt.scenario_grid) {
  const r = W24.termsRow(g.tot_yoy_pct);
  if (Math.abs(r.cpi_fwd12_median_pct - g.cpi_fwd12_median_pct) > 0.001 ||
      r.bucket !== g.bucket) ttOk = false;
}
check("bucket términos JS == Python (-10..10%)", ttOk);
let auOk = true;
for (const g of au.scenario_grid) {
  const r = W24.autoRow(g.saar_m);
  if (Math.abs(r.spy_fwd12_median_pct - g.spy_fwd12_median_pct) > 0.001 ||
      r.bucket !== g.bucket) auOk = false;
}
check("bucket autos JS == Python (10..20 M)", auOk);
let scOk = true;
for (const g of sc.scenario_grid) {
  const r = W24.semiRow(g.soxx_move_pct);
  if (Math.abs(r.soxl_implied_pct - g.soxl_implied_pct) > 0.001 ||
      Math.abs(r.soxl_3x_naive_pct - g.soxl_3x_naive_pct) > 0.001)
    scOk = false;
}
check("regresión SOXL JS == Python (-5..5%)", scOk);
let dgOk = true;
for (const g of dg.scenario_grid) {
  const r = W24.dgroRow(g.weight_dgro_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) dgOk = false;
}
check("mezcla DGRO/VIG JS == Python (0..100%)", dgOk);

const ttS = sandbox.TERMSTRADE_DATA.series,
      auS = sandbox.AUTOSALES_DATA.series,
      scS = sandbox.SEMICONDUCTORS_DATA.series,
      dgS = sandbox.DGRO_DATA.series;
check("series ola 24 alineadas",
  ttS.tot.length === ttS.dates.length &&
  ttS.exp.length === ttS.dates.length &&
  ttS.imp.length === ttS.dates.length &&
  auS.total.length === auS.dates.length &&
  auS.light.length === auS.dates.length &&
  auS.total3.length === auS.dates.length &&
  scS.smh.length === scS.dates.length &&
  scS.soxx.length === scS.dates.length &&
  scS.spy.length === scS.dates.length &&
  dgS.dgro.length === dgS.dates.length &&
  dgS.vig.length === dgS.dates.length &&
  dgS.spy.length === dgS.dates.length);

try {
  els["tt-scenario"].value = "10";
  els["tt-scenario"]._ev.input();
  check("slider términos 10% reproduce rejilla Python",
    els["tt-readout"].textContent.includes(
      tt.scenario_grid[tt.scenario_grid.length - 1].bucket));
  els["tt-scenario"].value = "0"; els["tt-scenario"]._ev.input();
  els["au-scenario"].value = "20";
  els["au-scenario"]._ev.input();
  check("slider autos 20M reproduce bucket Python",
    els["au-readout"].textContent.includes(
      au.scenario_grid[au.scenario_grid.length - 1].bucket));
  els["au-scenario"].value = "16"; els["au-scenario"]._ev.input();
  els["sc-scenario"].value = "5";
  els["sc-scenario"]._ev.input();
  check("slider SOXX +5% reproduce regresión Python",
    els["sc-readout"].textContent.includes(
      fmt(sc.scenario_grid[sc.scenario_grid.length - 1]
        .soxl_implied_pct, 1)));
  els["sc-scenario"].value = "1"; els["sc-scenario"]._ev.input();
  els["dg-scenario"].value = "100";
  els["dg-scenario"]._ev.input();
  check("slider DGRO 100% reproduce mezcla Python",
    els["dg-readout"].textContent.includes(
      fmt(dg.scenario_grid[dg.scenario_grid.length - 1].cagr_pct, 1)));
  els["dg-scenario"].value = "50"; els["dg-scenario"]._ev.input();
  els["tt-show-imp"].checked = false;
  els["tt-show-imp"]._ev.change();
  els["au-show-light"].checked = false;
  els["au-show-light"]._ev.change();
  els["sc-show-spy"].checked = false;
  els["sc-show-spy"]._ev.change();
  els["dg-show-spy"].checked = false;
  els["dg-show-spy"]._ev.change();
  els["tt-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["au-chart"]._ev.mousemove({ clientX: 450 });
  els["sc-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["dg-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 24 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones CIV-CVII + riesgos CLI (renumerado ola 33)",
  ["CIV.", "CV.", "CVI.", "CVII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 21 en CSS", css.includes("ola 24") && css.includes("polish 21"));
check("scripts defer ola 24",
  ["termstrade-data.js", "autosales-data.js",
   "semiconductors-data.js", "dgro-data.js", "wave24.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 24: todo OK");
process.exit(failures ? 1 : 0);
