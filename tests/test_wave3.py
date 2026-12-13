#!/usr/bin/env python3
"""Tests ola 3: DCF ilustrativo, payoff/VIX, Kelly. Sintético + datos reales.
Uso: .venv/bin/python tests/test_wave3.py"""
import json, math, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "valuation")); sys.path.insert(0, str(ROOT / "risk"))
from dcf_sensitivity import dcf, DEFAULTS          # noqa: E402
from options_iv import payoff, breakevens           # noqa: E402
from kelly_soxl import growth, kelly_fraction       # noqa: E402

ok = 0
def check(name, cond):
    global ok
    print(("OK   " if cond else "FAIL ") + name)
    assert cond, name
    ok += 1

# DCF: caso cerrado conocido — FCF constante 100, g=0, WACC=10%, gT=0:
# perpetuidad pura => EV = 100/0.10 = 1000 exacto
r = dcf(100, 0.0, 0.10, 0.0)
check("DCF perpetuidad EV=1000", abs(r["enterprise_value"] - 1000) < 1e-9)
# Gordon: con g=gT y crecimiento constante, EV = FCF1/(WACC-g)
r = dcf(100, 0.03, 0.10, 0.03)
check("DCF Gordon EV=FCF1/(WACC-g)", abs(r["enterprise_value"] - 103 / 0.07) < 1e-6)
try:
    dcf(100, 0.05, 0.02, 0.03); check("DCF WACC<=gT rechazado", False)
except ValueError:
    check("DCF WACC<=gT rechazado", True)
d = DEFAULTS
base = dcf(d["fcf0"], d["growth"], d["wacc"], d["terminal_growth"])
check("DCF TV share entre 0 y 100", 0 < base["tv_share_pct"] < 100)
check("DCF valor cae al subir WACC",
      dcf(100, .08, .11, .025)["value_per_share"] < base["value_per_share"])
check("DCF valor sube al subir gT",
      dcf(100, .08, .10, .035)["value_per_share"] > base["value_per_share"])

# Payoff: referencias exactas K=100, prima=5
check("payoff call", payoff("call", 120, 100, 5) == 15 and payoff("call", 80, 100, 5) == -5)
check("payoff put", payoff("put", 80, 100, 5) == 15 and payoff("put", 120, 100, 5) == -5)
check("payoff straddle", payoff("straddle", 100, 100, 5) == -10
      and payoff("straddle", 120, 100, 5) == 10)
check("breakevens", breakevens("call", 100, 5) == [105]
      and breakevens("straddle", 100, 5) == [90, 110])

# Kelly sintético: moneda 60% gana +100%, 40% pierde -100%*0.5 -> f* analítica
# g'(f)=0: 0.6/(1+f) = 0.2/(1-0.5f) => f = 0.8
r = np.array([1.0] * 60 + [-0.5] * 40)
check("Kelly sintético f*=0.8", abs(kelly_fraction(r) - 0.8) < 1e-3)
check("Kelly g cóncava: g(f*)>g(2f*)", growth(r, 0.8) > growth(r, 1.6))
check("Kelly ruina => -inf", growth(np.array([-0.6]), 2.0) == float("-inf"))
check("Kelly sin ventaja => f*~0",
      kelly_fraction(np.array([0.1, -0.1] * 50)) < 0.01)

# Datos reales: outputs coherentes con el corte de las olas 1-2
vx = json.loads((ROOT / "outputs/vix_term_summary.json").read_text())
ke = json.loads((ROOT / "outputs/kelly_summary.json").read_text())
dc = json.loads((ROOT / "outputs/dcf_summary.json").read_text())
check("VIX corte 2026-12-11", vx["meta"]["cutoff"] == "2026-12-11")
check("VIX 4 patas presentes", set(vx["latest"]["values"]) ==
      {"VIX9D", "VIX", "VIX3M", "VIX6M"})
check("VIX pendiente = VIX3M-VIX",
      abs(vx["stats"]["slope_vix3m_minus_vix_now"] -
          (vx["latest"]["values"]["VIX3M"] - vx["latest"]["values"]["VIX"])) < 0.011)
check("VIX contango+inversión ~100%",
      abs(vx["stats"]["pct_days_contango_slope_pos"] +
          vx["stats"]["pct_days_inverted_slope_neg"] - 100) < 0.2)
check("Kelly corte y f* en (0,2)", ke["meta"]["cutoff"] == "2026-12-11"
      and 0 < ke["kelly_f_star"] < 2)
full = [x for x in ke["scaled_history"] if x["f"] == 1.0][0]
check("Kelly f=1 reproduce múltiplo ola 1 (63.119)",
      abs(full["final_multiple"] - 63.119) < 0.01)
check("Kelly media < f* en DD histórico",
      [x for x in ke["scaled_history"] if x["f"] == ke["kelly_half"]][0]
      ["max_drawdown_pct"] > full["max_drawdown_pct"])
mc = ke["monte_carlo"]
check("MC: más f => más DD>80",
      mc["1.0000"]["pct_paths_dd_over_80"] >
      mc[f"{ke['kelly_quarter']:.4f}"]["pct_paths_dd_over_80"])
check("DCF base == outputs", abs(dc["base"]["value_per_share"] -
      round(base["value_per_share"], 4)) < 1e-9)
print(f"\n{ok}/{ok} OK")
