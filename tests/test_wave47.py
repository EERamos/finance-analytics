#!/usr/bin/env python3
"""Tests ola 47: PCE profesional, estructuras
comercial/otras, Alemania EWG/HEZU, SPYD/VYM.
Uso: .venv/bin/python tests/test_wave47.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_professional_detail as ppd
import structures_commercial_other as sco
import germany_ewg_hezu as ger
import high_dividend_spyd_vym as spv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("legal sintético: 159,2/301,9 = 52,73% aprox y buckets",
      ppd.share_pct(52.75, 100) == 52.75
      and ppd.bucket_of(39.99) == "Legal <40% profesional"
      and ppd.bucket_of(40) == "40–50%"
      and ppd.bucket_of(50) == "50–60%"
      and ppd.bucket_of(60) == "Legal >60% profesional")
check("comercial sintético: 63,22/100 = 63,22% y buckets",
      sco.share_pct(63.22, 100) == 63.22
      and sco.bucket_of(44.99) == "Comercial <45% com.+otras"
      and sco.bucket_of(45) == "45–55%"
      and sco.bucket_of(55) == "55–65%"
      and sco.bucket_of(65) == "Comercial >65% com.+otras")
check("mezcla EWG sintética: 50/50 de +10% y 0% = +5% mensual",
      ger.mix_stats(pd.DataFrame({"EWG": [10.0], "HEZU": [0.0]}),
                    50)["multiple"] == 1.05
      and ger.beta_to(pd.Series([2.042, -4.084]),
                      pd.Series([2.0, -4.0])) == 1.021
      and ger.FEES_PCT == {"EWG": 0.49, "HEZU": 0.53})
check("mezcla SPYD sintética: 50/50 de +10% y 0% = +5% mensual",
      spv.mix_stats(pd.DataFrame({"SPYD": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and spv.beta_to(pd.Series([1.78, -3.56]),
                      pd.Series([2.0, -4.0])) == 0.89
      and spv.FEES_PCT == {"SPYD": 0.07, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pceprof_summary.json")
check("legal 52,75% profesional p31,3, contabilidad 25,72%, resto 21,53%",
      s["current"]["legal_prof_pct"] == 52.75
      and s["current"]["acct_prof_pct"] == 25.72
      and s["current"]["resid_prof_pct"] == 21.53
      and s["current"]["legal_percentile"] == 31.3
      and s["current"]["prof_other_pct"] == 17.41
      and s["current"]["prof_pce_pct"] == 1.45
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "50–60%")
check("profesional: ratio legal/contabilidad 2,05, legal +10,23% i.a.",
      s["current"]["prof_bn"] == 301.9
      and s["current"]["legal_bn"] == 159.2
      and s["current"]["acct_bn"] == 77.7
      and s["current"]["ratio_legal_acct"] == 2.05
      and s["current"]["legal_yoy_pct"] == 10.23
      and s["current"]["acct_yoy_pct"] == 4.74
      and s["current"]["corr_forward_spy"] == -0.077
      and s["buckets"][0]["years"] == 0
      and sum(b["years"] for b in s["buckets"]) == 66)

p = load("structcommother_summary.json")
check("comercial 63,22% del par, otras 36,78%, ratio 1,719",
      p["current"]["comm_pair_pct"] == 63.22
      and p["current"]["other_pair_pct"] == 36.78
      and p["current"]["ratio_comm_other"] == 1.719
      and p["current"]["comm_percentile"] == 61.9
      and p["current"]["pair_total_pct"] == 49.07
      and p["current"]["comm_total_pct"] == 31.02
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "55–65%")
check("comercial +3,46% i.a., otras +3,05%, máximo 1988 mínimo 1943",
      p["current"]["comm_yoy_pct"] == 3.46
      and p["current"]["other_yoy_pct"] == 3.05
      and p["current"]["total_yoy_pct"] == -1.15
      and p["current"]["corr_forward_spy"] == -0.053
      and p["current"]["comm_max_year"] == 1988
      and p["current"]["comm_min_year"] == 1943
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("germany_summary.json")
check("EWG 1,921x CAGR 5,51% vs HEZU 10,13% vs SPY 13,24%, sin GFC",
      c["current"]["ewg"]["multiple"] == 1.921
      and c["current"]["ewg"]["cagr_pct"] == 5.51
      and c["current"]["hezu"]["cagr_pct"] == 10.13
      and c["current"]["spy"]["cagr_pct"] == 13.24
      and c["current"]["ezu"]["cagr_pct"] == 6.96
      and c["current"]["months"] == 146
      and c["current"]["start"] == "2014-09-23"
      and c["current"]["asof"] == "2026-11-30")
check("Alemania: corr 0,883, betas SPY 1,021/0,837, yield 2,11/2,64",
      c["current"]["corr_ewg_hezu"] == 0.883
      and c["current"]["beta_ewg_spy"] == 1.021
      and c["current"]["beta_hezu_spy"] == 0.837
      and c["current"]["ewg"]["max_dd_monthly_pct"] == -41.7
      and c["current"]["hezu"]["max_dd_monthly_pct"] == -25.7
      and c["current"]["ewg_own_start"] == "1996-03-18"
      and c["current"]["ewg_dist_yield_pct"] == 2.11
      and c["current"]["hezu_dist_yield_pct"] == 2.64
      and c["current"]["fees_pct"] == {"EWG": 0.49, "HEZU": 0.53}
      and "HEWG" in c["meta"]["note"]
      and c["scenario_grid"][3]["cagr_pct"] == 7.91)

v = load("spydvym_summary.json")
check("SPYD 2,705x CAGR 9,39% vs VYM 11,36% vs SPY 13,86%, sin GFC",
      v["current"]["spyd"]["multiple"] == 2.705
      and v["current"]["spyd"]["cagr_pct"] == 9.39
      and v["current"]["vym"]["cagr_pct"] == 11.36
      and v["current"]["spy"]["cagr_pct"] == 13.86
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 133
      and v["current"]["start"] == "2015-10-22"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"SPYD": 0.07, "VYM": 0.04})
check("SPYD/VYM: corr 0,924, betas 0,89/0,811, DD −36,6/−24,0, yield 4,34/2,35",
      v["current"]["corr_spyd_vym"] == 0.924
      and v["current"]["beta_spyd_spy"] == 0.89
      and v["current"]["beta_vym_spy"] == 0.811
      and v["current"]["spyd"]["max_dd_monthly_pct"] == -36.6
      and v["current"]["vym"]["max_dd_monthly_pct"] == -24.0
      and v["current"]["vym_own"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["spyd_dist_yield_pct"] == 4.34
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["spyd_dist_growth_pct"] == 2.89
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 10.46)

# notebooks ola 47
for nb_name in ("profesional_pce_y_estructuras_comercial_otras.ipynb",
                "alemania_ewg_hezu_y_spyd_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 47: todo OK")
sys.exit(1 if FAIL else 0)
