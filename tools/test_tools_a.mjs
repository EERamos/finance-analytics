// Tests for the English finance tools in docs/herramientas/:
// dca-vs-lump-sum.html, drawdown-recovery.html, position-sizing.html
// Run: node tools/test_tools_a.mjs
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");

function loadCalc(file, fnName) {
  const html = readFileSync(join(root, "docs/herramientas", file), "utf8");
  const m = html.match(/\/\*CALC-BEGIN\*\/([\s\S]*?)\/\*CALC-END\*\//);
  if (!m) throw new Error(`no CALC block in ${file}`);
  return new Function(`${m[1]}; return ${fnName};`)();
}

const dcaVsLumpSum = loadCalc("dca-vs-lump-sum.html", "dcaVsLumpSum");
const drawdownRecovery = loadCalc("drawdown-recovery.html", "drawdownRecovery");
const positionSizing = loadCalc("position-sizing.html", "positionSizing");

let passed = 0, failed = 0;
function check(name, cond, detail = "") {
  if (cond) { passed++; console.log(`ok   ${name}`); }
  else { failed++; console.log(`FAIL ${name} ${detail}`); }
}
const approx = (a, b, tol = 1e-6) => Math.abs(a - b) <= tol;

// --- Drawdown recovery: gain needed = d / (1 - d) ---
check("-50% needs +100%", approx(drawdownRecovery(100, 50, 8).gainNeededPct, 100));
check("-50% of $100k leaves $50k", approx(drawdownRecovery(100000, 50, 8).trough, 50000));
check("+50% after -50% only reaches $75k",
  approx(drawdownRecovery(100000, 50, 8).samePctGainValue, 75000));
check("-10% needs +11.111...%",
  approx(drawdownRecovery(100, 10, 8).gainNeededPct, 100 / 9, 1e-9));
check("-90.5% needs +952.63% (formula value)",
  approx(drawdownRecovery(100, 90.5, 8).gainNeededPct, 0.905 / 0.095 * 100, 1e-9));
check("recovery gain restores the peak",
  approx(drawdownRecovery(100000, 37, 8).trough *
         (1 + drawdownRecovery(100000, 37, 8).gainNeededPct / 100), 100000, 1e-6));
check("years to recover from -50% at 8% = ln2/ln1.08 ≈ 9.006",
  approx(drawdownRecovery(100, 50, 8).yearsToRecover,
         Math.log(2) / Math.log(1.08), 1e-9));
check("0% return never recovers",
  drawdownRecovery(100, 50, 0).yearsToRecover === Infinity);
check("0% drop needs 0% gain, 0 years",
  drawdownRecovery(100, 0, 8).gainNeededPct === 0 &&
  drawdownRecovery(100, 0, 8).yearsToRecover === 0);

// --- Position sizing: shares = risk$ / (entry - stop), rounded down ---
const ps = positionSizing(50000, 1, 50, 45, 65);
check("risk budget = 1% of $50k = $500", approx(ps.riskDollars, 500));
check("per-share risk = 50 - 45 = $5", approx(ps.perShareRisk, 5));
check("shares = 500 / 5 = 100", ps.shares === 100);
check("position value = 100 × $50 = $5,000", approx(ps.positionValue, 5000));
check("position is 10% of account", approx(ps.pctOfAccount, 10));
check("actual risk at stop = $500", approx(ps.actualRisk, 500));
check("reward at $65 target = $1,500", approx(ps.reward, 1500));
check("R multiple = 15/5 = 3", approx(ps.rMultiple, 3));
const psFloor = positionSizing(10000, 1, 30, 27, 40); // $100 / $3 = 33.33
check("shares rounded down (33.33 -> 33)", psFloor.shares === 33);
check("floored risk stays within budget", psFloor.actualRisk <= psFloor.riskDollars);
check("stop above entry is invalid",
  positionSizing(50000, 1, 50, 55, 65).valid === false &&
  positionSizing(50000, 1, 50, 55, 65).shares === 0);
check("stop equal to entry is invalid",
  positionSizing(50000, 1, 50, 50, 65).valid === false);

// --- DCA vs lump sum schedule ---
const flat = dcaVsLumpSum(120000, 12, 10, 0, 0);
check("0% return, 0% cash: lump = amount", approx(flat.lump, 120000));
check("0% return, 0% cash: DCA = amount", approx(flat.dca, 120000));
check("installment = 120000 / 12 = $10,000", approx(flat.installment, 10000));
const oneShot = dcaVsLumpSum(120000, 1, 10, 8, 4);
check("deploying in 1 month equals lump sum", approx(oneShot.dca, oneShot.lump, 1e-6));
const ex = dcaVsLumpSum(120000, 12, 10, 8, 4);
check("example lump = 120000 × 1.08^10 ≈ $259,071",
  approx(ex.lump, 120000 * Math.pow(1.08, 10), 0.01), `got ${ex.lump}`);
check("example DCA ≈ $254,596", approx(ex.dca, 254596, 1), `got ${ex.dca}`);
check("example lump ahead by ≈ $4,475", approx(ex.diff, 4475, 1), `got ${ex.diff}`);
check("series has horizon*12 + 1 points", ex.series.length === 121);
check("fully invested after deployment (cash = 0 at month 12+)",
  approx(ex.series[12].cash, 0, 1e-6) && ex.series[12].invested > 0);
check("installments sum to the amount by deployment end",
  approx(ex.series[0].cash, 120000) && approx(ex.series[12].cash, 0, 1e-6));
const falling = dcaVsLumpSum(120000, 12, 1, -20, 0);
check("in a falling market DCA ends ahead", falling.dca > falling.lump,
  `dca ${falling.dca} lump ${falling.lump}`);
const cashOnly = dcaVsLumpSum(120000, 12, 10, 8, 8);
check("cash yield = return: waiting costs nothing",
  approx(cashOnly.dca, cashOnly.lump, 0.01));

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
