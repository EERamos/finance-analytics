#!/usr/bin/env python3
"""Tests ola 33: gasto estatal/local por función, contribuciones
domésticas C/I/G, cuántica QTUM/QQQ, mercado extendido VXF/SPTM.
Uso: .venv/bin/python tests/test_wave33.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import state_local_expenditure_composition as sx
import domestic_contributions_gdp as dc
import quantum_qtum_qqq as qt
import extended_market_vxf_sptm as xm

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("gasto E/L sintético: 1330,288/4629,113 = 28,74% y buckets",
      sx.share_pct(1330.288, 4629.113) == 28.74
      and sx.bucket_of(19.99) == "Beneficios <20% gasto"
      and sx.bucket_of(20) == "20–25%"
      and sx.bucket_of(25) == "25–28%"
      and sx.bucket_of(28) == "Beneficios >28% gasto")
check("doméstico sintético: 2,78+3,74+0,97 = 7,49 y buckets",
      dc.domestic_pp(2.78, 3.74, 0.97) == 7.49
      and dc.bucket_of(-0.01) == "Doméstico <0 pp"
      and dc.bucket_of(0) == "0–2 pp"
      and dc.bucket_of(2) == "2–3,5 pp"
      and dc.bucket_of(3.5) == "Doméstico >3,5 pp")
check("mezcla QTUM sintética: 50/50 de +10% y 0% = +5% mensual",
      qt.mix_stats(pd.DataFrame({"QTUM": [10.0], "QQQ": [0.0]}),
                   50)["multiple"] == 1.05
      and qt.beta_to(pd.Series([2.558, -5.116]),
                     pd.Series([2.0, -4.0])) == 1.279
      and qt.FEES_PCT == {"QTUM": 0.40, "WQTM": 0.45})
check("mezcla VXF sintética: 50/50 de +10% y 0% = +5% mensual",
      xm.mix_stats(pd.DataFrame({"VXF": [10.0], "SPTM": [0.0]}),
                   50)["multiple"] == 1.05
      and xm.beta_to(pd.Series([2.308, -4.616]),
                     pd.Series([2.0, -4.0])) == 1.154
      and xm.FEES_PCT == {"VXF": 0.05, "SPTM": 0.03})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("stateexp_summary.json")
check("gasto E/L 14,0% PIB p80,9, consumo 65,29%, beneficios 28,74% p98,4",
      s["current"]["total_gdp_pct"] == 14.0
      and s["current"]["total_gdp_percentile"] == 80.9
      and s["current"]["consumption_share_pct"] == 65.29
      and s["current"]["benefits_share_pct"] == 28.74
      and s["current"]["benefits_share_percentile"] == 98.4
      and s["current"]["medicaid_benefits_pct"] == 83.16
      and s["current"]["interest_share_pct"] == 5.95
      and s["current"]["asof"] == "2026-09-30"
      and s["current"]["bucket_now"] == "Beneficios >28% gasto")
check("gasto E/L no anuncia: forward SPY 0,135, bucket >28% solo 9t, 314t",
      s["current"]["corr_forward_spy"] == 0.135
      and s["current"]["corr_consumption_benefits_share"] == -0.923
      and s["buckets"][3]["quarters"] == 9
      and s["buckets"][0]["spy_quarters"] == 6
      and s["buckets"][3]["spy_fwd4_median_pct"] == 21.57
      and sum(b["quarters"] for b in s["buckets"]) == 314
      and s["scenario_grid"][-1]["bucket"] == "Beneficios >28% gasto")

p = load("domestic_summary.json")
check("doméstico 7,49 pp p86,8 (C 2,78 I 3,74 G 0,97), PIB 4,3% SAAR",
      p["current"]["domestic_pp"] == 7.49
      and p["current"]["domestic_percentile"] == 86.8
      and p["current"]["pce_pp"] == 2.78
      and p["current"]["inv_pp"] == 3.74
      and p["current"]["gov_pp"] == 0.97
      and p["current"]["net_pp"] == -3.21
      and p["current"]["gdp_pct"] == 4.3
      and p["current"]["pce_median_pp"] == 2.04
      and p["current"]["bucket_now"] == "Doméstico >3,5 pp")
check("doméstico no anuncia: forward SPY -0,051, identidad 0,07 pp, 313t",
      p["current"]["corr_forward_spy"] == -0.051
      and p["current"]["identity_max_err_pp"] == 0.07
      and p["current"]["pce_largest_pct"] == 59.4
      and p["buckets"][0]["spy_fwd4_median_pct"] == 15.06
      and sum(b["quarters"] for b in p["buckets"]) == 313
      and p["scenario_grid"][-1]["bucket"] == "Doméstico >3,5 pp")

c = load("quantum_summary.json")
check("QTUM 5,38x CAGR 22,88% vs QQQ 17,47% vs SOXX 27,36% vs SPY 13,64%",
      c["current"]["qtum"]["multiple"] == 5.38
      and c["current"]["qtum"]["cagr_pct"] == 22.88
      and c["current"]["qqq"]["cagr_pct"] == 17.47
      and c["current"]["soxx"]["cagr_pct"] == 27.36
      and c["current"]["spy"]["cagr_pct"] == 13.64
      and c["current"]["months"] == 98
      and c["current"]["start"] == "2018-09-05")
check("nicho cuántico: corr 0,876, betas SPY 1,279/1,143, WQTM corto 0,79x",
      c["current"]["corr_qtum_qqq"] == 0.876
      and c["current"]["beta_qtum_spy"] == 1.279
      and c["current"]["beta_qqq_spy"] == 1.143
      and c["current"]["qtum"]["max_dd_monthly_pct"] == -34.5
      and c["current"]["wqtm_own"]["multiple"] == 0.79
      and c["current"]["wqtm_own_start"] == "2025-10-09"
      and c["current"]["fees_pct"] == {"QTUM": 0.4, "WQTM": 0.45}
      and c["scenario_grid"][3]["cagr_pct"] == 20.38
      and c["eras"][2]["spy_pct"] == 89.0)

v = load("extendedmarket_summary.json")
check("VXF 10,369x CAGR 9,88% vs SPTM 9,75% vs SPY 9,77%, comisiones 0,05/0,03",
      v["current"]["vxf"]["multiple"] == 10.369
      and v["current"]["vxf"]["cagr_pct"] == 9.88
      and v["current"]["sptm"]["cagr_pct"] == 9.75
      and v["current"]["spy"]["cagr_pct"] == 9.77
      and v["current"]["months"] == 298
      and v["current"]["start"] == "2002-01-04"
      and v["current"]["fees_pct"] == {"VXF": 0.05, "SPTM": 0.03})
check("extendido = beta: corr 0,927, betas SPY 1,154/1,012, vol dif. 7,359%",
      v["current"]["corr_vxf_sptm"] == 0.927
      and v["current"]["beta_vxf_spy"] == 1.154
      and v["current"]["beta_sptm_spy"] == 1.012
      and v["current"]["tracking_te_pct"] == 7.359
      and v["current"]["vxf_win_months_pct"] == 51.7
      and v["current"]["vxf_dist_growth_pct"] == 10.38
      and v["current"]["sptm_dist_growth_pct"] == 9.4
      and v["scenario_grid"][3]["cagr_pct"] == 9.89
      and v["eras"][0]["vxf_pct"] == 58.9)

# notebooks ola 33
for nb_name in ("gasto_estatal_y_contribuciones_domesticas.ipynb",
                "cuantica_y_mercado_extendido.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 33: todo OK")
sys.exit(1 if FAIL else 0)
