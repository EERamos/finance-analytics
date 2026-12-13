#!/usr/bin/env python3
"""Tests ola 35: detalle servicios PCE, residencial/no
residencial, fintech FINX/IPAY, mid cap IJH/VO.
Uso: .venv/bin/python tests/test_wave35.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_services_detail as ps
import residential_nonresidential_investment as rn
import fintech_finx_ipay as ft
import midcap_ijh_vo as md

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("salud sintético: 3825,9/22338 = 17,13% y buckets",
      ps.share_pct(3825.9, 22338.0) == 17.13
      and ps.bucket_of(24.99) == "Salud+vivienda <25% PCE"
      and ps.bucket_of(25) == "25–30%"
      and ps.bucket_of(30) == "30–33%"
      and ps.bucket_of(33) == "Salud+vivienda >33% PCE")
check("residencial sintético: 1173,6/33056,2 = 3,55% y buckets",
      rn.share_pct(1173.6, 33056.2) == 3.55
      and rn.bucket_of(3.49) == "Residencial <3,5% PIB"
      and rn.bucket_of(3.5) == "3,5–4,5%"
      and rn.bucket_of(4.5) == "4,5–5,5%"
      and rn.bucket_of(5.5) == "Residencial >5,5% PIB")
check("mezcla FINX sintética: 50/50 de +10% y 0% = +5% mensual",
      ft.mix_stats(pd.DataFrame({"FINX": [10.0], "IPAY": [0.0]}),
                   50)["multiple"] == 1.05
      and ft.beta_to(pd.Series([2.858, -5.716]),
                     pd.Series([2.0, -4.0])) == 1.429
      and ft.FEES_PCT == {"FINX": 0.68, "IPAY": 0.75})
check("mezcla IJH sintética: 50/50 de +10% y 0% = +5% mensual",
      md.mix_stats(pd.DataFrame({"IJH": [10.0], "VO": [0.0]}),
                   50)["multiple"] == 1.05
      and md.beta_to(pd.Series([2.202, -4.404]),
                     pd.Series([2.0, -4.0])) == 1.101
      and md.FEES_PCT == {"IJH": 0.05, "VO": 0.03})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pceserv_summary.json")
check("salud 17,13% p98,2, vivienda 17,97%, juntas 35,1% PCE/50,96% serv",
      s["current"]["health_pce_pct"] == 17.13
      and s["current"]["health_percentile"] == 98.2
      and s["current"]["housing_pce_pct"] == 17.97
      and s["current"]["hh_pce_pct"] == 35.1
      and s["current"]["hh_serv_pct"] == 50.96
      and s["current"]["fin_pce_pct"] == 8.04
      and s["current"]["asof"] == "2026-09-30"
      and s["current"]["bucket_now"] == "Salud+vivienda >33% PCE")
check("servicios no anuncian: forward SPY 0,249, buckets <30% sin SPY, 267t",
      s["current"]["corr_forward_spy"] == 0.249
      and s["current"]["health_max_pct"] == 17.24
      and s["buckets"][0]["spy_quarters"] == 0
      and s["buckets"][1]["spy_fwd4_median_pct"] is None
      and s["buckets"][3]["spy_fwd4_median_pct"] == 14.68
      and sum(b["quarters"] for b in s["buckets"]) == 267
      and s["scenario_grid"][-1]["bucket"] == "Salud+vivienda >33% PCE")

p = load("residnonres_summary.json")
check("residencial 3,55% p11,3 + no resid 15,01% p99,4 = fija 18,56% PIB",
      p["current"]["resid_gdp_pct"] == 3.55
      and p["current"]["resid_percentile"] == 11.3
      and p["current"]["nonres_gdp_pct"] == 15.01
      and p["current"]["nonres_percentile"] == 99.4
      and p["current"]["fixed_gdp_pct"] == 18.56
      and p["current"]["resid_fixed_pct"] == 19.13
      and p["current"]["resid_yoy_pct"] == -0.5
      and p["current"]["nonres_yoy_pct"] == 12.48
      and p["current"]["bucket_now"] == "3,5–4,5%")
check("residencial no anuncia: forward SPY -0,166, suelo 2,39% 2010, 315t",
      p["current"]["corr_forward_spy"] == -0.166
      and p["current"]["resid_min_pct"] == 2.39
      and p["current"]["resid_max_pct"] == 7.32
      and p["buckets"][1]["spy_fwd4_median_pct"] == 18.23
      and sum(b["quarters"] for b in p["buckets"]) == 315
      and p["scenario_grid"][-1]["bucket"] == "Residencial >5,5% PIB")

c = load("fintech_summary.json")
check("FINX 1,578x CAGR 4,59% vs IPAY 6,97% vs SPY 14,52% vs XLF 13,25%",
      c["current"]["finx"]["multiple"] == 1.578
      and c["current"]["finx"]["cagr_pct"] == 4.59
      and c["current"]["ipay"]["cagr_pct"] == 6.97
      and c["current"]["spy"]["cagr_pct"] == 14.52
      and c["current"]["xlf"]["cagr_pct"] == 13.25
      and c["current"]["months"] == 122
      and c["current"]["start"] == "2016-09-13")
check("beta fintech: corr 0,92, betas SPY 1,429/1,262, IPAY propio 1,964x",
      c["current"]["corr_finx_ipay"] == 0.92
      and c["current"]["beta_finx_spy"] == 1.429
      and c["current"]["beta_ipay_spy"] == 1.262
      and c["current"]["finx"]["max_dd_monthly_pct"] == -61.5
      and c["current"]["ipay_own"]["multiple"] == 1.964
      and c["current"]["ipay_own_start"] == "2015-07-16"
      and c["current"]["fees_pct"] == {"FINX": 0.68, "IPAY": 0.75}
      and c["current"]["ipay_dist_growth_pct"] is None
      and c["scenario_grid"][3]["cagr_pct"] == 5.92
      and c["eras"][1]["spy_pct"] == 24.7)

v = load("midcap_summary.json")
check("IJH 8,467x CAGR 9,81% vs VO 10,13% vs SPY 10,5%, comisiones 0,05/0,03",
      v["current"]["ijh"]["multiple"] == 8.467
      and v["current"]["ijh"]["cagr_pct"] == 9.81
      and v["current"]["vo"]["cagr_pct"] == 10.13
      and v["current"]["spy"]["cagr_pct"] == 10.5
      and v["current"]["mdy"]["cagr_pct"] == 9.59
      and v["current"]["months"] == 274
      and v["current"]["start"] == "2004-01-30"
      and v["current"]["fees_pct"] == {"IJH": 0.05, "VO": 0.03})
check("mid = beta: corr 0,979, betas SPY 1,101/1,088, vol dif. 3,52%",
      v["current"]["corr_ijh_vo"] == 0.979
      and v["current"]["beta_ijh_spy"] == 1.101
      and v["current"]["beta_vo_spy"] == 1.088
      and v["current"]["tracking_te_pct"] == 3.52
      and v["current"]["ijh_win_months_pct"] == 48.2
      and v["current"]["ijh_dist_growth_pct"] == 10.84
      and v["current"]["vo_dist_growth_pct"] == 11.31
      and v["scenario_grid"][3]["cagr_pct"] == 9.98
      and v["eras"][0]["ijh_pct"] == 32.9)

# notebooks ola 35
for nb_name in ("servicios_pce_e_inversion_residencial.ipynb",
                "fintech_y_midcap.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 35: todo OK")
sys.exit(1 if FAIL else 0)
