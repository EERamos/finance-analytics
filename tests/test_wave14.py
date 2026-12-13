#!/usr/bin/env python3
"""Tests ola 14: hogares, manufactura, carry MXN, VVIX/SKEW.
Uso: .venv/bin/python tests/test_wave14.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import household_balance_sheet as hh
import manufacturing_cycle as mf
import mxn_carry as ca
import vol_of_vol_skew as ta

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("buckets tarjetas: fronteras 2,5/3,5/4,5",
      hh.bucket_of(2.0) == "<2,5%" and hh.bucket_of(2.5) == "2,5–3,5%"
      and hh.bucket_of(3.5) == "3,5–4,5%" and hh.bucket_of(4.5) == ">4,5%")
qidx = pd.date_range("2020-01-01", periods=12, freq="QS")
mort = pd.Series([2, 2, 2, 2, 3, 5, 9, 7, 4, 3, 2, 2], index=qidx,
                 dtype=float)
card = pd.Series([3.0] * 12, index=qidx)
midx = pd.date_range("2020-01-31", periods=36, freq="ME")
usrec = pd.Series([0] * 12 + [1] * 3 + [0] * 21, index=midx, dtype=float)
eps = hh.delinq_around_recessions(mort, card, usrec)
check("morosidad sintética: pico tras inicio de recesión",
      len(eps) == 1 and eps[0]["mort_peak_lag_q"] > 0
      and eps[0]["mort_peak_8q_pct"] == 9.0)
check("buckets IPMAN: fronteras -5/0/3",
      mf.bucket_of(-6) == "Contracción (<−5%)"
      and mf.bucket_of(-5) == "−5 a 0%" and mf.bucket_of(0) == "0 a +3%"
      and mf.bucket_of(3) == "Expansión (>+3%)")
idx = pd.date_range("2020-01-31", periods=24, freq="ME")
x = pd.Series([float(i * i % 17) for i in range(24)], index=idx)
ll = mf.lead_lag(x, x.shift(3), [0, 3])
check("lead-lag manufactura sintético: corr 1 en rezago verdadero",
      ll[1]["corr"] == 1.0 and ll[0]["corr"] < 1.0)
check("carry 12m aritmética: diferencial menos depreciación",
      ca.carry_return_12m(6, 10) == -4 and ca.carry_return_12m(6, -10) == 16
      and ca.carry_return_12m(2.69, 0) == 2.69)
diff = pd.Series([12.0] * 14, index=pd.date_range("2020-01-31",
                                                  periods=14, freq="ME"))
fx = pd.Series([20.0] * 14, index=diff.index)
d = ca.monthly_carry(diff, fx)
check("carry mensual sintético: FX plano -> total = diferencial/12",
      len(d) == 12 and (d["total_pct"] == 1.0).all())
check("buckets VVIX/SKEW: fronteras",
      ta.bucket_of(79) == "VVIX <80" and ta.bucket_of(80) == "80–100"
      and ta.bucket_of(120) == "VVIX >120"
      and ta.bucket_of(119, ta.SKEW_BUCKETS) == "SKEW <120"
      and ta.bucket_of(150, ta.SKEW_BUCKETS) == "SKEW >150")

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

h = load("household_summary.json")
check("TDSP 11,11% al 2026-04 pct 22,1; tarjetas 2,62% al 2026-07",
      h["current"]["tdsp"]["current_pct"] == 11.11
      and h["current"]["tdsp"]["asof"] == "2026-04-01"
      and h["current"]["tdsp"]["percentile"] == 22.1
      and h["current"]["card_delinq"]["current_pct"] == 2.62
      and h["current"]["card_delinq"]["asof"] == "2026-07-01")
check("hipoteca/ingreso 58,4% vs máximo ~100% en 2007",
      h["current"]["mort_income"]["current_pct"] == 58.43
      and h["current"]["mort_income"]["max_pct"] > 99
      and h["current"]["mort_income"]["max_date"][:4] == "2007"
      and h["current"]["debt_gdp"]["percentile"] < 5)
check("morosidad llega tarde: pico tras inicio en 2 de 3 recesiones",
      h["current"]["recessions_since_1991"] == 3
      and h["current"]["mort_peak_after_start"] == 2
      and h["episodes"][1]["mort_peak_8q_pct"] == 11.48
      and h["episodes"][1]["mort_peak_lag_q"] == 8)
check("buckets tarjetas no monótonos (extremo = pocos trimestres GFC)",
      h["buckets"][2]["pct_recession_next8q"]
      > h["buckets"][3]["pct_recession_next8q"]
      and h["buckets"][3]["quarters"] == 5)

m = load("manufacturing_summary.json")
check("IPMAN +1,97% i.a. al 2026-10, TCU 76,8% pct 22,3",
      m["current"]["ipman_yoy_pct"] == 1.97
      and m["current"]["ipman_asof"] == "2026-10-31"
      and m["current"]["tcu_pct"] == 76.8
      and m["current"]["tcu_percentile"] == 22.3)
check("corr contemporánea 0,54 pero forward ~0; SPY adelanta",
      m["current"]["corr_ip_yoy_spy_same12"] == 0.544
      and abs(m["current"]["corr_ip_yoy_spy_fwd12"]) < 0.1
      and max(m["lead_lag"], key=lambda r: r["corr"])["lag_months"] == -3)
check("bucket contracción rindió más forward que expansión",
      m["buckets"][0]["spy_fwd12_median_pct"]
      > m["buckets"][3]["spy_fwd12_median_pct"]
      and sum(b["months"] for b in m["buckets"]) == 406)
check("NAPM retirado declarado en meta",
      "NAPM" in m["meta"]["series"] and "retirado" in m["meta"]["series"])

c = load("mxncarry_summary.json")
check("diferencial 2,69 pp al 2026-10 pct 5,0; USDMXN 19,73",
      c["current"]["diff_pp"] == 2.69
      and c["current"]["diff_asof"] == "2026-10-31"
      and c["current"]["diff_percentile"] == 5.0
      and c["current"]["usdmxn"] == 19.73)
check("carry 3,116x CAGR 3,92% DD -33,4% peor mes -16,79% 2020-03",
      c["current"]["multiple"] == 3.116
      and c["current"]["cagr_pct"] == 3.92
      and c["current"]["max_dd_pct"] == -33.4
      and c["current"]["worst_month_pct"] == -16.79
      and c["current"]["worst_month_date"] == "2020-03-31"
      and c["current"]["skew_monthly"] < -1)
check("carry no diversifica: corr SPY 0,57, peor decil negativo",
      c["current"]["corr_carry_spy"] == 0.568
      and c["current"]["carry_median_spy_worst_decile_pct"] < -3
      and c["current"]["carry_sum_pct"] > 0 > c["current"]["fx_sum_pct"])
check("rejilla carry mapea diferencial-depreciación",
      [g for g in c["scenario_grid"] if g["diff_pp"] == 6][0]
      ["ret_dep_10_pct"] == -4)

t = load("tailhedge_summary.json")
check("VVIX 106,25 pct 80,2 y SKEW 140,92 pct 89,6 al 2026-12-11",
      t["current"]["vvix"]["current"] == 106.25
      and t["current"]["vvix"]["percentile"] == 80.2
      and t["current"]["skew"]["current"] == 140.92
      and t["current"]["skew"]["percentile"] == 89.6
      and t["current"]["vvix"]["asof"] == "2026-12-11")
check("forward casi nulo: corr VVIX 0,16 SKEW 0,05",
      t["current"]["corr_vvix_fwd6"] == 0.155
      and t["current"]["corr_skew_fwd6"] == 0.054
      and abs(t["current"]["corr_vvix_worst_dd6"]) < 0.1)
check("buckets VVIX/SKEW suman meses y extremo = caída más profunda",
      sum(b["months"] for b in t["vvix_buckets"]) == 239
      and sum(b["months"] for b in t["skew_buckets"]) == 407
      and t["vvix_buckets"][3]["worst_dd_6m_median_pct"]
      < t["vvix_buckets"][0]["worst_dd_6m_median_pct"])

# notebooks ola 14
for nb_name in ("balance_hogar_y_manufactura.ipynb",
                "carry_mxn_y_colas.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 14: todo OK")
sys.exit(1 if FAIL else 0)
