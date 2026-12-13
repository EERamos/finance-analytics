#!/usr/bin/env python3
"""Tests ola 39: salud PCE hospitales/médicos, equipo
transporte/industrial, REIT hipotecarios REM/MORT,
cash cows COWZ/CALF.
Uso: .venv/bin/python tests/test_wave39.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_health_detail as pr
import equipment_transport_industrial as es
import mortgage_reit_rem_mort as rb
import cash_cows_cowz_calf as dv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("salud sintético: 1612/3569,1 = 45,17% y buckets",
      pr.share_pct(1612.0, 3569.1) == 45.17
      and pr.bucket_of(49.99) == "Hospitales <50% hosp.+méd."
      and pr.bucket_of(50) == "50–60%"
      and pr.bucket_of(60) == "60–70%"
      and pr.bucket_of(70) == "Hospitales >70% hosp.+méd.")
check("equipo sintético: 354,7/2054,8 = 17,26% y buckets",
      es.share_pct(354.7, 2054.8) == 17.26
      and es.bucket_of(39.99) == "Transporte <40% transp.+ind."
      and es.bucket_of(40) == "40–45%"
      and es.bucket_of(45) == "45–50%"
      and es.bucket_of(50) == "Transporte >50% transp.+ind.")
check("mezcla REM sintética: 50/50 de +10% y 0% = +5% mensual",
      rb.mix_stats(pd.DataFrame({"REM": [10.0], "MORT": [0.0]}),
                   50)["multiple"] == 1.05
      and rb.beta_to(pd.Series([2.312, -4.624]),
                     pd.Series([2.0, -4.0])) == 1.156
      and rb.FEES_PCT == {"REM": 0.48, "MORT": 0.43})
check("mezcla COWZ sintética: 50/50 de +10% y 0% = +5% mensual",
      dv.mix_stats(pd.DataFrame({"COWZ": [10.0], "CALF": [0.0]}),
                   50)["multiple"] == 1.05
      and dv.beta_to(pd.Series([1.984, -3.968]),
                     pd.Series([2.0, -4.0])) == 0.992
      and dv.FEES_PCT == {"COWZ": 0.49, "CALF": 0.59})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcehealth_summary.json")
check("hospitales 45,17% salud, médicos 23,51%, 65,76% hosp.+méd.",
      s["current"]["hosp_health_pct"] == 45.17
      and s["current"]["phys_health_pct"] == 23.51
      and s["current"]["hosp_hospphys_pct"] == 65.76
      and s["current"]["ratio_hosp_phys"] == 1.921
      and s["current"]["hosp_percentile"] == 89.7
      and s["current"]["health_pce_pct"] == 17.1
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "60–70%")
check("salud anual no anuncia: forward SPY 0,245, bucket >70% 0 años",
      s["current"]["corr_forward_spy"] == 0.245
      and s["current"]["hosp_max_pct"] == 67.36
      and s["current"]["hosp_max_year"] == 1982
      and s["buckets"][0]["spy_fwd1_median_pct"] is None
      and s["buckets"][2]["spy_fwd1_median_pct"] == 15.92
      and s["buckets"][3]["years"] == 0
      and s["buckets"][3]["recession_share_pct"] is None
      and sum(b["years"] for b in s["buckets"]) == 96)

p = load("equipdetail_summary.json")
check("equipo: información 45,75%, industrial 19,63%, transporte 17,26%",
      p["current"]["info_equip_pct"] == 45.75
      and p["current"]["ind_equip_pct"] == 19.63
      and p["current"]["trans_equip_pct"] == 17.26
      and p["current"]["other_equip_pct"] == 17.35
      and p["current"]["trans_transind_pct"] == 46.79
      and p["current"]["ratio_trans_ind"] == 0.879
      and p["current"]["parts_sum_bn"] == p["current"]["equip_bn"]
      and p["current"]["bucket_now"] == "45–50%")
check("información +41,74% i.a., transporte −1,90%, forward SPY −0,096",
      p["current"]["info_yoy_pct"] == 41.74
      and p["current"]["trans_yoy_pct"] == -1.9
      and p["current"]["corr_forward_spy"] == -0.096
      and p["current"]["trans_min_pct"] == 30.44
      and p["buckets"][0]["quarters"] == 6
      and p["buckets"][2]["spy_fwd4_median_pct"] == 15.99
      and sum(b["quarters"] for b in p["buckets"]) == 315)

c = load("mortreit_summary.json")
check("REM 1,400x CAGR 2,23% vs MORT 2,20% vs SPY 14,45% vs VNQ 7,51%",
      c["current"]["rem"]["multiple"] == 1.4
      and c["current"]["rem"]["cagr_pct"] == 2.23
      and c["current"]["mort"]["cagr_pct"] == 2.2
      and c["current"]["spy"]["cagr_pct"] == 14.45
      and c["current"]["vnq"]["cagr_pct"] == 7.51
      and c["current"]["months"] == 183
      and c["current"]["start"] == "2011-08-17")
check("hipotecarios: corr 0,997, betas SPY 1,156/1,176, REM propio pierde",
      c["current"]["corr_rem_mort"] == 0.997
      and c["current"]["beta_rem_spy"] == 1.156
      and c["current"]["beta_mort_spy"] == 1.176
      and c["current"]["mort"]["max_dd_monthly_pct"] == -59.7
      and c["current"]["rem_own"]["multiple"] == 0.606
      and c["current"]["rem_own_start"] == "2007-05-04"
      and c["current"]["fees_pct"] == {"REM": 0.48, "MORT": 0.43}
      and c["scenario_grid"][3]["cagr_pct"] == 2.22
      and c["eras"][1]["spy_pct"] == 24.7)

v = load("cashcows_summary.json")
check("COWZ 3,183x CAGR 13,08% vs CALF 10,32% vs SPY 14,21%, sin GFC",
      v["current"]["cowz"]["multiple"] == 3.183
      and v["current"]["cowz"]["cagr_pct"] == 13.08
      and v["current"]["calf"]["cagr_pct"] == 10.32
      and v["current"]["spy"]["cagr_pct"] == 14.21
      and v["current"]["ijr"]["cagr_pct"] == 9.03
      and v["current"]["months"] == 113
      and v["current"]["start"] == "2017-06-19"
      and v["current"]["fees_pct"] == {"COWZ": 0.49, "CALF": 0.59})
check("cash cows: corr 0,884, betas 0,992/1,146, vol CALF mayor",
      v["current"]["corr_cowz_calf"] == 0.884
      and v["current"]["beta_cowz_spy"] == 0.992
      and v["current"]["beta_calf_spy"] == 1.146
      and v["current"]["cowz"]["vol_pct"] == 19.18
      and v["current"]["calf"]["vol_pct"] == 23.47
      and v["current"]["cowz_dist_yield_pct"] == 2.03
      and v["current"]["calf_dist_yield_pct"] == 1.16
      and v["scenario_grid"][3]["cagr_pct"] == 11.86
      and v["eras"][0]["cowz_pct"] == 24.4)

# notebooks ola 39
for nb_name in ("salud_pce_y_equipo_detalle.ipynb",
                "reit_hipotecarios_y_cash_cows.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 39: todo OK")
sys.exit(1 if FAIL else 0)
