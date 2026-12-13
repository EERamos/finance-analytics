#!/usr/bin/env python3
"""Tests ola 45: PCE sin fines de lucro, estructuras
alojamiento/salud, India INDA/INDY, VIG/VYM.
Uso: .venv/bin/python tests/test_wave45.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_nonprofit_detail as npd
import structures_lodging_health as slh
import india_inda_indy as ind
import dividend_growth_yield_vig_vym as vvy

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("NPISH sintético: 610,622/20840 = 2,93% y buckets",
      npd.share_pct(610.622, 20840) == 2.93
      and npd.bucket_of(1.79) == "NPISH <1,8% PCE"
      and npd.bucket_of(1.8) == "1,8–2,2%"
      and npd.bucket_of(2.2) == "2,2–2,7%"
      and npd.bucket_of(2.7) == "NPISH >2,7% PCE")
check("salud sintético: 66,753/98,182 = 67,99% y buckets",
      slh.share_pct(66.753, 98.182) == 67.99
      and slh.bucket_of(54.99) == "Salud <55% aloj.+salud"
      and slh.bucket_of(55) == "55–65%"
      and slh.bucket_of(65) == "65–75%"
      and slh.bucket_of(75) == "Salud >75% aloj.+salud")
check("mezcla INDA sintética: 50/50 de +10% y 0% = +5% mensual",
      ind.mix_stats(pd.DataFrame({"INDA": [10.0], "INDY": [0.0]}),
                    50)["multiple"] == 1.05
      and ind.beta_to(pd.Series([1.356, -2.712]),
                      pd.Series([2.0, -4.0])) == 0.678
      and ind.FEES_PCT == {"INDA": 0.61, "INDY": 0.65})
check("mezcla VIG sintética: 50/50 de +10% y 0% = +5% mensual",
      vvy.mix_stats(pd.DataFrame({"VIG": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and vvy.beta_to(pd.Series([1.666, -3.332]),
                      pd.Series([2.0, -4.0])) == 0.833
      and vvy.FEES_PCT == {"VIG": 0.04, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcenonprofit_summary.json")
check("NPISH final 2,93% PCE, bruta 11,08%, ingresos 73,59% bruta",
      s["current"]["final_pce_pct"] == 2.93
      and s["current"]["final_serv_pct"] == 4.25
      and s["current"]["gross_pce_pct"] == 11.08
      and s["current"]["receipts_gross_pct"] == 73.59
      and s["current"]["final_gross_pct"] == 26.41
      and s["current"]["ratio_gross_final"] == 3.787
      and s["current"]["final_pce_percentile"] == 83.6
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "NPISH >2,7% PCE")
check("NPISH: identidad exacta, trimestral existe, forward −0,064",
      s["current"]["identity_resid_max_bn"] == 0.001
      and s["current"]["q_asof"] == "2026-07-01"
      and s["current"]["q_final_bn_saar"] == 685.5
      and s["current"]["corr_forward_spy"] == -0.064
      and s["current"]["final_pce_max_year"] == 2020
      and s["buckets"][0]["spy_years"] == 0
      and sum(b["years"] for b in s["buckets"]) == 66)

p = load("structlodghealth_summary.json")
check("salud 67,99% del par, alojamiento 32,01%, ratio 2,124",
      p["current"]["health_pair_pct"] == 67.99
      and p["current"]["lodging_pair_pct"] == 32.01
      and p["current"]["ratio_health_lodging"] == 2.124
      and p["current"]["health_percentile"] == 77.3
      and p["current"]["pair_total_pct"] == 10.26
      and p["current"]["health_total_pct"] == 6.97
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "65–75%")
check("salud +6,89% i.a., alojamiento −0,59%, padres distintos",
      p["current"]["health_yoy_pct"] == 6.89
      and p["current"]["lodging_yoy_pct"] == -0.59
      and p["current"]["lodging_other_pct"] == 18.19
      and p["current"]["health_commhealth_pct"] == 22.48
      and p["current"]["corr_forward_spy"] == 0.196
      and p["current"]["health_max_year"] == 1976
      and p["current"]["health_min_year"] == 1933
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("india_summary.json")
check("INDA 2,367x CAGR 6,01% vs INDY 6,26% vs SPY 13,99%, sin GFC común",
      c["current"]["inda"]["multiple"] == 2.367
      and c["current"]["inda"]["cagr_pct"] == 6.01
      and c["current"]["indy"]["cagr_pct"] == 6.26
      and c["current"]["spy"]["cagr_pct"] == 13.99
      and c["current"]["eem"]["cagr_pct"] == 4.23
      and c["current"]["months"] == 177
      and c["current"]["start"] == "2012-02-03"
      and c["current"]["asof"] == "2026-11-30")
check("India: corr 0,984, betas SPY 0,678/0,688, yield irregular",
      c["current"]["corr_inda_indy"] == 0.984
      and c["current"]["beta_inda_spy"] == 0.678
      and c["current"]["beta_indy_spy"] == 0.688
      and c["current"]["inda"]["max_dd_monthly_pct"] == -34.0
      and c["current"]["indy_own_start"] == "2009-11-20"
      and c["current"]["inda_dist_yield_pct"] == 0.0
      and c["current"]["indy_dist_yield_pct"] == 8.54
      and c["current"]["inda_dist_growth_pct"] is None
      and c["current"]["fees_pct"] == {"INDA": 0.61, "INDY": 0.65}
      and c["scenario_grid"][3]["cagr_pct"] == 6.15)

v = load("vigvym_summary.json")
check("VIG 6,88x CAGR 10,12% vs VYM 9,19% vs SPY 10,61%, con GFC",
      v["current"]["vig"]["multiple"] == 6.88
      and v["current"]["vig"]["cagr_pct"] == 10.12
      and v["current"]["vym"]["cagr_pct"] == 9.19
      and v["current"]["spy"]["cagr_pct"] == 10.61
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 240
      and v["current"]["start"] == "2006-11-16"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"VIG": 0.04, "VYM": 0.04})
check("VIG/VYM: corr 0,946, betas 0,833/0,867, DD −41,1/−51,8, yield 1,53/2,35",
      v["current"]["corr_vig_vym"] == 0.946
      and v["current"]["beta_vig_spy"] == 0.833
      and v["current"]["beta_vym_spy"] == 0.867
      and v["current"]["vig"]["max_dd_monthly_pct"] == -41.1
      and v["current"]["vym"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["vig_dist_yield_pct"] == 1.53
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["vig_dist_growth_pct"] == 7.69
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 9.68)

# notebooks ola 45
for nb_name in ("npish_pce_y_estructuras_alojamiento_salud.ipynb",
                "india_y_vig_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 45: todo OK")
sys.exit(1 if FAIL else 0)
