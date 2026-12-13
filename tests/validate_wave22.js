"use strict";
/* Validación web ola 22 sin navegador: stub DOM/canvas, ejecuta todos
   los docs/*.js (olas 1-21 + polish) y comprueba cifras renderizadas
   == outputs/*.json y escenarios ola 22 JS == Python.
   Uso: node tests/validate_wave22.js  (exit != 0 si algo falla) */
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
  "app.js", "risk.js", "wave3.js", "wave4.js", "wave5.js", "wave6.js",
  "wave7.js", "wave8.js", "wave9.js", "wave10.js", "wave11.js", "wave12.js", "wave13.js", "wave14.js", "wave15.js", "wave16.js", "wave17.js", "wave18.js", "wave19.js", "wave20.js", "wave21.js", "wave22.js",
  "polish.js"];
for (const f of files) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "docs", f), "utf8"),
                  sandbox, { filename: f });
}



check("olas 1-22 + polish ejecutan sin error con stub DOM", true);

const load = f => JSON.parse(fs.readFileSync(path.join(ROOT, "outputs", f)));
const jt = load("jolts_summary.json"),
      ib = load("breadth_summary.json"),
      ip = load("infra_summary.json"),
      mq = load("momqual_summary.json");
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });

check("tira edición XCIV-XCVII con cifras",
  els["strip-jolts"].textContent.includes(fmt(jt.current.hires_rate_pct, 1)) &&
  els["strip-breadth"].textContent.includes(fmt(ib.current.headline_pct, 1)) &&
  els["strip-infra"].textContent.includes(fmt(Math.abs(ip.current.beta_pave_10), 1)) &&
  els["strip-momqual"].textContent.includes(fmt(mq.current.mtum.cagr_pct, 1)));
check("intro JOLTS declara congelación y paro",
  els["jt-intro"].innerHTML.includes(fmt(jt.current.hires_per_layoff, 1)) &&
  els["jt-intro"].innerHTML.includes("congelado"));
check("intro amplitud declara proxy sin ponderar",
  els["ib-intro"].innerHTML.includes(fmt(ib.current.breadth3_pct, 0)) &&
  els["ib-intro"].innerHTML.includes("sin ponderar"));
check("intro PAVE declara beta y yield",
  els["ip-intro"].innerHTML.includes(fmt(ip.current.y10_pct, 2)) &&
  els["ip-intro"].innerHTML.includes("Beta"));
check("intro MTUM/QUAL declara correlación",
  els["mq-intro"].innerHTML.includes(fmt(mq.current.corr_mtum_qual, 2)) &&
  els["mq-intro"].innerHTML.includes("beta"));

/* JS == Python: régimen JOLTS, bucket amplitud, beta PAVE, mezcla MTUM */
const W22 = sandbox.FA_WAVE22;
let jtOk = true;
for (const g of jt.scenario_grid) {
  const r = W22.joltsRow(g.hires_rate_pct);
  if (Math.abs(r.unrate_chg6_median_pp - g.unrate_chg6_median_pp) > 0.001 ||
      r.bucket !== g.bucket) jtOk = false;
}
check("régimen JOLTS JS == Python (2,8..5%)", jtOk);
let ibOk = true;
for (const g of ib.scenario_grid) {
  const r = W22.breadthRow(g.breadth_pct);
  if (Math.abs(r.cpi_fwd12_median_pct - g.cpi_fwd12_median_pct) > 0.001 ||
      r.bucket !== g.bucket) ibOk = false;
}
check("bucket amplitud JS == Python (0..87,5%)", ibOk);
let ipOk = true;
for (const g of ip.scenario_grid) {
  const r = W22.infraRow(g.d10_pp);
  if (Math.abs(r.pave_implied_beta_pct - g.pave_implied_beta_pct) > 0.001 ||
      Math.abs(r.igf_implied_beta_pct - g.igf_implied_beta_pct) > 0.001 ||
      Math.abs(r.pave_implied_roll_pct - g.pave_implied_roll_pct) > 0.001)
    ipOk = false;
}
check("beta PAVE/IGF JS == Python (-1..1 pp)", ipOk);
let mqOk = true;
for (const g of mq.scenario_grid) {
  const r = W22.momQualRow(g.weight_mtum_pct);
  if (Math.abs(r.cagr_pct - g.cagr_pct) > 0.001 ||
      Math.abs(r.multiple - g.multiple) > 0.001) mqOk = false;
}
check("mezcla MTUM/QUAL JS == Python (0..100%)", mqOk);

const jtS = sandbox.JOLTS_DATA.series,
      ibS = sandbox.BREADTH_DATA.series,
      ipS = sandbox.INFRA_DATA.series,
      mqS = sandbox.MOMQUAL_DATA.series;
check("series ola 22 alineadas",
  jtS.hrate.length === jtS.dates.length &&
  jtS.lrate.length === jtS.dates.length &&
  jtS.unrate.length === jtS.dates.length &&
  ibS.breadth.length === ibS.dates.length &&
  ibS.median.length === ibS.dates.length &&
  ibS.headline.length === ibS.dates.length &&
  ipS.pave.length === ipS.dates.length &&
  ipS.igf.length === ipS.dates.length &&
  ipS.spy.length === ipS.dates.length &&
  mqS.mtum.length === mqS.dates.length &&
  mqS.qual.length === mqS.dates.length &&
  mqS.spy.length === mqS.dates.length);

try {
  els["jt-scenario"].value = "5";
  els["jt-scenario"]._ev.input();
  check("slider contratación 5% reproduce rejilla Python",
    els["jt-readout"].textContent.includes(
      jt.scenario_grid[jt.scenario_grid.length - 1].bucket));
  els["jt-scenario"].value = "3.4"; els["jt-scenario"]._ev.input();
  els["ib-scenario"].value = "87.5";
  els["ib-scenario"]._ev.input();
  check("slider amplitud 87,5% reproduce bucket Python",
    els["ib-readout"].textContent.includes(
      ib.scenario_grid[ib.scenario_grid.length - 1].bucket));
  els["ib-scenario"].value = "75"; els["ib-scenario"]._ev.input();
  els["ip-scenario"].value = "1";
  els["ip-scenario"]._ev.input();
  check("slider 10a +1pp reproduce beta Python",
    els["ip-readout"].textContent.includes(
      fmt(Math.abs(ip.scenario_grid[ip.scenario_grid.length - 1]
        .igf_implied_beta_pct), 1)));
  els["ip-scenario"].value = "0.5"; els["ip-scenario"]._ev.input();
  els["mq-scenario"].value = "100";
  els["mq-scenario"]._ev.input();
  check("slider MTUM 100% reproduce mezcla Python",
    els["mq-readout"].textContent.includes(
      fmt(mq.scenario_grid[mq.scenario_grid.length - 1].cagr_pct, 1)));
  els["mq-scenario"].value = "50"; els["mq-scenario"]._ev.input();
  els["jt-show-unrate"].checked = false;
  els["jt-show-unrate"]._ev.change();
  els["ib-show-headline"].checked = false;
  els["ib-show-headline"]._ev.change();
  els["ip-show-spy"].checked = false;
  els["ip-show-spy"]._ev.change();
  els["mq-show-spy"].checked = false;
  els["mq-show-spy"]._ev.change();
  els["jt-chart"]._ev.keydown({ key: "ArrowLeft", preventDefault() {} });
  els["ib-chart"]._ev.mousemove({ clientX: 450 });
  els["ip-chart"]._ev.keydown({ key: "ArrowRight", preventDefault() {} });
  els["mq-chart"]._ev.mousemove({ clientX: 450 });
  check("interacción ola 22 sin error", true);
} catch (e) { check("interacción: " + e.message, false); }

const html = fs.readFileSync(path.join(ROOT, "docs/index.html"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "docs/style.css"), "utf8");
check("secciones XCIV-XCVII + riesgos CLI (renumerado ola 33)",
  ["XCIV.", "XCV.", "XCVI.", "XCVII.", "CLI."]
    .every(n => html.includes(n)));
const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
check("ids sin duplicados", new Set(ids).size === ids.length);
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map(m => m[1]);
check("anclas con destino", anchors.every(a => ids.includes(a)));
check("polish 19 en CSS", css.includes("ola 22") && css.includes("polish 19"));
check("scripts defer ola 22",
  ["jolts-data.js", "breadth-data.js",
   "infra-data.js", "momqual-data.js", "wave22.js"]
    .every(f => html.includes(`<script defer src="${f}">`)));
check("sin gradientes", !/linear-gradient/i.test(css));
check("disclaimer visible", html.includes("no es asesoramiento"));

console.log(failures ? failures + " FALLOS" : "Validación ola 22: todo OK");
process.exit(failures ? 1 : 0);
