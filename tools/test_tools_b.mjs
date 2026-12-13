// Tests for the three English tools (options payoff, Mexico inflation, USD/MXN).
// Extracts the /*CALC-BEGIN*/.../*CALC-END*/ block from each page so the code
// under test is exactly the code shipped in the HTML.
// Run: node tools/test_tools_b.mjs
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
function loadCalc(page) {
  const html = readFileSync(join(root, "docs/herramientas", page), "utf8");
  const m = html.match(/\/\*CALC-BEGIN\*\/([\s\S]*?)\/\*CALC-END\*\//);
  if (!m) throw new Error(`no CALC block in ${page}`);
  const names = ["optionPayoff","optionSummary","inflationCalc","convert",
    "depreciationPerYear","USDMXN_2003","USDMXN_YEARS"]
    .filter(n => m[1].includes(n));
  return new Function(`${m[1]}; return { ${names.join(", ")} };`)();
}

let passed = 0, failed = 0;
function eq(name, got, want, tol = 1e-9) {
  const ok = want === Infinity ? got === Infinity : Math.abs(got - want) <= tol;
  if (ok) { passed++; console.log(`ok   ${name}`); }
  else { failed++; console.log(`FAIL ${name}: got ${got}, want ${want}`); }
}

// --- Options payoff ---
const opt = loadCalc("options-payoff.html");
// Long call K=100, premium 5
eq("call at 90 loses premium", opt.optionPayoff("call", 90, 100, 5), -5);
eq("call at strike loses premium", opt.optionPayoff("call", 100, 100, 5), -5);
eq("call at breakeven 105 = 0", opt.optionPayoff("call", 105, 100, 5), 0);
eq("call at 120 = 15", opt.optionPayoff("call", 120, 100, 5), 15);
let s = opt.optionSummary("call", 100, 5);
eq("call breakeven", s.breakeven, 105);
eq("call max loss", s.maxLoss, -5);
eq("call max gain unlimited", s.maxGain, Infinity);
// Long put K=100, premium 5
eq("put at 110 loses premium", opt.optionPayoff("put", 110, 100, 5), -5);
eq("put at breakeven 95 = 0", opt.optionPayoff("put", 95, 100, 5), 0);
eq("put at 80 = 15", opt.optionPayoff("put", 80, 100, 5), 15);
eq("put at 0 = 95 (capped)", opt.optionPayoff("put", 0, 100, 5), 95);
s = opt.optionSummary("put", 100, 5);
eq("put breakeven", s.breakeven, 95);
eq("put max gain", s.maxGain, 95);
eq("put max loss", s.maxLoss, -5);
// Bull call spread 100/110, pay 5 receive 2 (net 3)
eq("bull at 90 = -3", opt.optionPayoff("bull", 90, 100, 5, 110, 2), -3);
eq("bull at breakeven 103 = 0", opt.optionPayoff("bull", 103, 100, 5, 110, 2), 0);
eq("bull at 110 = 7 (cap)", opt.optionPayoff("bull", 110, 100, 5, 110, 2), 7);
eq("bull at 140 still 7 (capped)", opt.optionPayoff("bull", 140, 100, 5, 110, 2), 7);
s = opt.optionSummary("bull", 100, 5, 110, 2);
eq("bull breakeven", s.breakeven, 103);
eq("bull max gain", s.maxGain, 7);
eq("bull max loss", s.maxLoss, -3);
eq("bull net cost", s.netCost, 3);

// --- Mexico inflation ---
const inf = loadCalc("mexico-inflation.html");
let r = inf.inflationCalc(100000, 10, 4);
eq("inflation future cost 100k/10y/4%", r.futureCost, 148024.43, 0.01);
eq("inflation buying power", r.buyingPower, 67556.42, 0.01);
eq("inflation loss pesos", r.loss, 32443.58, 0.01);
eq("inflation loss pct", r.lossPct, 32.44, 0.01);
eq("inflation series length", r.series.length, 11);
eq("inflation series year 0 cost", r.series[0].futureCost, 100000);
r = inf.inflationCalc(50000, 1, 0);
eq("zero inflation: cost unchanged", r.futureCost, 50000);
eq("zero inflation: no loss", r.lossPct, 0);
r = inf.inflationCalc(100, 2, 10);
eq("100 at 10% 2y costs 121", r.futureCost, 121, 1e-9);
eq("buying power 100/1.21", r.buyingPower, 82.6446, 0.001);

// --- USD/MXN ---
const fx = loadCalc("usd-mxn.html");
eq("2003 rate constant", fx.USDMXN_2003, 11.36);
eq("$1000 at 20 = 20000 MXN", fx.convert(1000, 20, "usd-mxn"), 20000);
eq("20000 MXN at 20 = $1000", fx.convert(20000, 20, "mxn-usd"), 1000);
eq("$1000 in 2003 = 11360 MXN", fx.convert(1000, fx.USDMXN_2003, "usd-mxn"), 11360);
eq("11360 MXN at 20 = $568", fx.convert(11360, 20, "mxn-usd"), 568);
eq("round trip", fx.convert(fx.convert(1234.5, 17.3, "usd-mxn"), 17.3, "mxn-usd"), 1234.5, 1e-9);
eq("depreciation 11.36->20 over 23y ~2.49%/yr",
   fx.depreciationPerYear(20, 11.36, 23), 2.4898, 0.001);
eq("no depreciation if rate unchanged", fx.depreciationPerYear(15, 15, 10), 0);

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
