#!/usr/bin/env python3
"""Tests ola 12: prima plazo/curva, prima riesgo, small/value, petróleo.
Uso: .venv/bin/python tests/test_wave12.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import term_premium_curve as tp
import equity_risk_premium as erp
import small_value_live as sv
import oil_shock as oil

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("10a implícito = expectativas + prima",
      tp.implied_10y(4.105, 0.9) == 5.005
      and tp.implied_10y(4.105, -1.0) == 3.105)
idx = pd.date_range("2020-01-31", periods=36, freq="ME")
spread = pd.Series([0.5] * 6 + [-0.2] * 6 + [0.1] + [-0.3] * 3
                   + [0.5] * 20, index=idx)
usrec = pd.Series([0] * 20 + [1] * 4 + [0] * 12, index=idx)
eps = tp.inversion_episodes(spread, usrec)
check("episodios inversión: fusión hueco<=3m y adelanto",
      len(eps) == 1 and eps[0]["months_inverted"] == 9
      and eps[0]["lead_to_recession_m"] == 14
      and not eps[0]["false_alarm_24m"])
eps_far = tp.inversion_episodes(
    spread, pd.Series([0] * 36, index=idx))
check("sin recesión en 24m = falsa alarma",
      eps_far[0]["false_alarm_24m"]
      and eps_far[0]["lead_to_recession_m"] is None)
check("Gordon: prima y g requerido inversos",
      abs(erp.gordon_erp(1.075, 3.855, 4.93)) < 1e-9
      and erp.required_growth(1.075, 4.93) == 3.855
      and erp.required_growth(1.075, 4.93, 3.0) == 6.855)
lvl = pd.Series([100, 120, 60, 90],
                index=pd.date_range("2020-01-31", periods=4, freq="ME"))
check("drawdown máximo sintético -50%",
      sv.max_drawdown(lvl)[0] == -50.0)
check("buckets petróleo: fronteras -15/-5/5/15/25",
      oil.bucket_of(-20) == "<−15%" and oil.bucket_of(-15) == "−15 a −5%"
      and oil.bucket_of(0) == "−5 a +5%" and oil.bucket_of(15) == "+15 a +25%"
      and oil.bucket_of(25) == ">+25%")

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

t = load("termpremium_summary.json")
check("curva desinvertida +0,14/+0,51 pp al 2026-12-11, prima 0,90%",
      t["current"]["t10y2y_pp"] == 0.14
      and t["current"]["t10y3m_pp"] == 0.51
      and t["current"]["t10y2y_asof"] == "2026-12-11"
      and t["current"]["term_premium_pct"] == 0.9
      and t["current"]["term_premium_asof"] == "2026-12-04")
check("descomposición suma: expectativas + prima = 10a del corte",
      abs(t["current"]["expectations_pct"]
          + t["current"]["term_premium_pct"]
          - t["current"]["decomp_dgs10_pct"]) < 0.02)
check("10a-3m: 6 episodios, 5 con recesión, falsa 2022 larga",
      t["stats"]["t10y3m"]["episodes"] == 6
      and t["stats"]["t10y3m"]["with_recession_24m"] == 5
      and t["episodes_10y3m"][-1]["false_alarm_24m"]
      and t["episodes_10y3m"][-1]["months_inverted"] == 30
      and t["stats"]["t10y3m"]["lead_median_m"] == 10.0)
check("10a-2a: falsas alarmas 1998 y 2022",
      [e["start"][:4] for e in t["episodes_10y2y"]
       if e["false_alarm_24m"]] == ["1998", "2022"])
check("rejilla prima monótona, prima 0 = expectativas",
      all(a["implied_10y_pct"] < b["implied_10y_pct"] for a, b in
          zip(t["scenario_grid"], t["scenario_grid"][1:]))
      and abs(t["scenario_grid"][2]["implied_10y_pct"]
              - t["current"]["expectations_pct"]) < 0.001)

e = load("erp_summary.json")
check("SPY D/P 1,075% al 2026-12-11; 10a 4,93 real 2,80",
      e["current"]["spy_div_yield_pct"] == 1.075
      and e["current"]["spy_cutoff"] == "2026-12-11"
      and e["current"]["dgs10_pct"] == 4.93
      and e["current"]["dfii10_real_pct"] == 2.8
      and e["current"]["breakeven_pp"] == 2.13)
check("g* bono 3,855% y prima a g=4 casi cero",
      e["current"]["required_g_to_match_bond_pct"] == 3.855
      and abs(e["current"]["erp_at_g4_pp"]) < 0.2
      and e["current"]["required_g_for_erp3_pct"] == 6.855)
check("CAPE detenido 30,8 en 2023-09, percentil >90 (no fingido)",
      e["current"]["last_cape"] == 30.8
      and e["current"]["last_cape_date"] == "2023-09-01"
      and e["current"]["cape_percentile"] > 90)
check("quintil caro rinde menos a 10a real que el barato",
      e["forward_10y_by_cape_yield_quintile"][0]
       ["fwd_real_10y_median_pct"]
      < e["forward_10y_by_cape_yield_quintile"][4]
       ["fwd_real_10y_median_pct"]
      and e["stats"]["corr_cape_yield_vs_fwd_real_10y"] > 0.4)

s = load("smallvalue_summary.json")
check("común 2000-05→2026-11, ratios bajo pico -44,7/-51,9%",
      s["current"]["start_month"] == "2000-05-31"
      and s["current"]["asof_month"] == "2026-11-30"
      and s["current"]["small"]["vs_peak_pct"] == -44.7
      and s["current"]["value"]["vs_peak_pct"] == -51.9)
check("exceso ganado en 2000, devuelto 2020-2026",
      s["eras"][0]["iwm_minus_spy_cagr_pp"] > 4
      and s["eras"][2]["iwm_minus_spy_cagr_pp"] < -4
      and s["eras"][0]["iwd_minus_iwf_cagr_pp"] > 6)
check("rodante 3a: IWM hoy negativo, IWD positivo; <50% ventanas +",
      s["current"]["small"]["roll36_current_pp"] < 0
      and s["current"]["value"]["roll36_current_pp"] > 0
      and s["current"]["small"]["roll36_pct_positive"] < 50)
check("mezcla IWM: vol crece con peso, CAGR casi plano",
      all(a["vol_pct"] <= b["vol_pct"] for a, b in
          zip(s["blend_grid"], s["blend_grid"][1:]))
      and abs(s["blend_grid"][-1]["cagr_pct"]
              - s["blend_grid"][0]["cagr_pct"]) < 0.2)

o = load("oil_summary.json")
check("WTI $84,21 al 2026-12-08, percentil 83,5",
      o["current"]["wti_usd"] == 84.21
      and o["current"]["wti_asof"] == "2026-12-08"
      and o["current"]["wti_percentile"] == 83.5)
check("spike >15%: 22 meses, SPY mismo mes mediano positivo",
      o["spikes"]["gt15"]["months"] == 22
      and o["spikes"]["gt15"]["spy_same"]["median_pct"] == 3.03
      and o["spikes"]["gt15"]["xle_minus_spy_median_pp"] > 5)
check("XLE no cubre el peor decil de SPY",
      o["current"]["xle_median_in_worst_spy_decile_pct"] < -5
      and o["current"]["corr_spy_xle_monthly"] > 0.5)
check("buckets suman los meses y rejilla mapea a buckets",
      sum(b["months"] for b in o["buckets"]) == o["current"]["months"]
      and [g for g in o["scenario_grid"] if g["shock_pct"] == 20][0]
       ["bucket"] == "+15 a +25%")

# notebooks ola 12
for nb_name in ("prima_plazo_y_riesgo.ipynb",
                "small_value_y_petroleo.ipynb"):
    nb = json.loads((ROOT / "notebooks" / nb_name).read_text())
    code = ["\n".join(c_["source"]) for c_ in nb["cells"]
            if c_["cell_type"] == "code"]
    check(f"notebook {nb_name}: sin outputs guardados",
          all(not c_.get("outputs") for c_ in nb["cells"]
              if c_["cell_type"] == "code"))
    ns = {}
    try:
        for src in code:
            exec(compile(src, nb_name, "exec"), ns)
        ok = True
    except Exception as ex:  # noqa: BLE001
        ok = False
        print("  error notebook:", ex)
    check(f"notebook {nb_name}: celdas ejecutan contra outputs/", ok)

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 12: todo OK")
sys.exit(1 if FAIL else 0)
