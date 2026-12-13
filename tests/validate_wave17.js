"use strict";
/* Validación web ola 17 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-16 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 17 JS == Python.
   Uso: node tests/validate_wave17.js  (exit != 0 si algo falla) */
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
  "cryptovol-data.js",
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-17 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const cc = load("consumercredit_summary.json"),
      cp = load("corpprofits_summary.json"),
      em = load("emdebt_summary.json"),
      cv = load("cryptovol_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición LXIX-LXXII con cifras",
  els["strip-consumercredit"].textContent.includes(fmt(cc.current.rev_yoy_pct, 1)) &&
  els["strip-corpprofits"].textContent.includes(fmt(cp.current.share_pct, 1)) &&
  els["strip-emdebt"].textContent.includes(fmt(em.current.emb.cagr_pct, 1)) &&
  els["strip-cryptovol"].textContent.includes(fmt(cv.current.corr90, 2)));
check("intro crédito declara ratio y proxies 2024",
  els["ccr-intro"].innerHTML.includes(fmt(cc.current.credit_to_dspi_pct, 0)) &&
  els["ccr-intro"].innerHTML.includes("2024"));
check("intro beneficios declara máximo y no-margen-S&P",
  els["cp-intro"].innerHTML.includes(fmt(cp.current.share_pct, 1)) &&
  els["cp-intro"].innerHTML.includes("máximo histórico"));
check("intro EM declara beta dólar",
  els["em-intro"].innerHTML.includes(fmt(em.current.emlc.beta_uup, 1)) &&
  els["em-intro"].innerHTML.includes("dólar"));
check("intro BTC declara drawdown y correlación",
  els["cv-intro"].innerHTML.includes(fmt(cv.current.corr90, 2)) &&
  els["cv-intro"].innerHTML.includes("sin recuperar"));

/* JS == Python: buckets crédito/cuota/vol y beta EM */
const W17 = sandbox.FA_WAVE17;
let ccOk = true;
for (const g of cc.scenario_grid) {
  const r = W17.consumerCreditRow(g.rev_yoy_pct);
  if (Math.abs(r.card_change_fwd4q_median_pp -
               g.card_change_fwd4q_median_pp) > 0.001 ||
      r.bucket !== g.bucket) ccOk = false;
}
check("bucket revolving JS == Python (-5..15%)", ccOk);
let cpOk = true;
for (const g of cp.scenario_grid) {
  const r = W17.corpProfitsRow(g.share_pct);
  if (Math.abs(r.share_change_fwd12q_median_pp -
               g.share_change_fwd12q_median_pp) > 0.001 ||
      r.bucket !== g.bucket) cpOk = false;
}
check("bucket cuota beneficio JS == Python (4..14%)", cpOk);
let emOk = true;
for (const g of em.scenario_grid) {
  const r = W17.emDebtRow(g.dollar_move_pct);
  if (Math.abs(r.emlc_implied_pct - g.emlc_implied_pct) > 0.001 ||
      Math.abs(r.emb_implied_pct - g.emb_implied_pct) > 0.001)
    emOk = false;
}
check("beta dólar JS == Python (-10..10%)", emOk);
let cvOk = true;
for (const g of cv.scenario_grid) {
  const r = W17.cryptoVolRow(g.vol90_pct);
  if (Math.abs(r.btc_fwd90_median_pct - g.btc_fwd90_median_pct) > 0.001 ||
      r.bucket !== g.bucket) cvOk = false;
}
check("bucket vol BTC JS == Python (30..110%)", cvOk);

const ccS = sandbox.CONSUMERCREDIT_DATA.series,
      cpS = sandbox.CORPPROFITS_DATA.series,
      emS = sandbox.EMDEBT_DATA.series,
      cvS = sandbox.CRYPTOVOL_DATA.series;
check("series ola 17 alineadas",
  ccS.rev_yoy.length === ccS.dates.length &&
  ccS.non_yoy.length === ccS.dates.length &&
  cpS.share.length === cpS.dates.length &&
  cpS.share_pre.length === cpS.dates.length &&
  emS.emb.length === emS.dates.length &&
  emS.emlc.length === emS.dates.length &&
  emS.agg.length === emS.dates.length &&
  cvS.corr90.length === cvS.dates.length &&
  cvS.vol90.length === cvS.dates.length);

try {
  els["ccr-scenario"].value = "15";
  els["ccr-scenario"]._ev.input();
  check("slider revolving 15% reproduce rejilla Python",
    els["ccr-readout"].textContent.includes(
      cc.scenario_grid[cc.scenario_grid.length - 1].bucket));
  els["ccr-scenario"].value = "2.5"; els["ccr-scenario"]._ev.input();
  els["cp-scenario"].value = "14";
  els["cp-scenario"]._ev.input();
  check("slider cuota 14% reproduce bucket Python",
    els["cp-readout"].textContent.includes(
      cp.scenario_grid[cp.scenario_grid.length - 1].bucket));
  els["cp-scenario"].value = "12"; els["cp-scenario"]._ev.input();
  els["em-scenario"].value = "10";
  els["em-scenario"]._ev.input();
  check("slider dólar +10% reproduce beta Python",
    els["em-readout"].textContent.includes(
      fmt(em.scenario_grid[em.scenario_grid.length - 1]
        .emlc_implied_pct, 1)));
  els["em-scenario"].value = "5"; els["em-scenario"]._ev.input();
  els["cv-scenario"].value = "110";
  els["cv-scenario"]._ev.input();
  check("slider vol 110% reproduce bucket Python",
    els["cv-readout"].textContent.includes(
      cv.scenario_grid[cv.scenario_grid.length - 1].bucket));
  els["cv-scenario"].value = "50"; els["cv-scenario"]._ev.input();
  els["ccr-show-non"].checked = false;
  els["ccr-show-non"]._ev.change();
  els["cp-show-pre"].checked = false;
  els["cp-show-pre"]._ev.change();
  els["em-show-agg"].checked = false;
  els["em-show-agg"]._ev.change();
  els["cv-show-vol"].checked = true;
  els["cv-show-vol"]._ev.change();
  check("toggle vol BTC cambia nota a volatilidad",
    els["cv-note"].textContent.includes("vol realizada"));
  els["cv-show-vol"].checked = false;
  els["cv-show-vol"]._ev.change();
  els["ccr-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["cp-chart"]._ev.mousemove({ clientX: 450 });
  els["em-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["cv-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 17 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones LXIX-LXXII + riesgos CLI (renumerado ola 33)",
  ["LXIX.", "LXX.", "LXXI.", "LXXII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 14 en CSS", css.includes("ola 17") && css.includes("polish 14"));
check("scripts defer ola 17",
  ["consumercredit-data.js", "corpprofits-data.js",
   "emdebt-data.js", "cryptovol-data.js", "wave17.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 17: todo OK");
process.exit(failures ? 1 : 0);
