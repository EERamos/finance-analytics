#!/usr/bin/env python3
"""Tests ola 43: finanzas PCE seguros/imputados/cargos,
estructuras salud/educación, China internet KWEB/CQQQ,
foso ancho MOAT/MOTI.
Uso: .venv/bin/python tests/test_wave43.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_financial_detail as pf
import structures_health_education as hd
import china_internet_kweb_cqqq as kw
import wide_moat_moat_moti as mo

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("finanzas sintético: 542,263/1649,282 = 32,88% y buckets",
      pf.share_pct(542.263, 1649.282) == 32.88
      and pf.bucket_of(37.99) == "Seguros <38% finanzas"
      and pf.bucket_of(38) == "38–45%"
      and pf.bucket_of(45) == "45–55%"
      and pf.bucket_of(55) == "Seguros >55% finanzas")
check("salud sintético: 66,753/94,097 = 70,94% y buckets",
      hd.share_pct(66.753, 94.097) == 70.94
      and hd.bucket_of(59.99) == "Salud <60% salud+educ."
      and hd.bucket_of(60) == "60–70%"
      and hd.bucket_of(70) == "70–80%"
      and hd.bucket_of(80) == "Salud >80% salud+educ.")
check("mezcla KWEB sintética: 50/50 de +10% y 0% = +5% mensual",
      kw.mix_stats(pd.DataFrame({"KWEB": [10.0], "CQQQ": [0.0]}),
                   50)["multiple"] == 1.05
      and kw.beta_to(pd.Series([1.366, -2.732]),
                     pd.Series([2.0, -4.0])) == 0.683
      and kw.FEES_PCT == {"KWEB": 0.69, "CQQQ": 0.65})
check("mezcla MOAT sintética: 50/50 de +10% y 0% = +5% mensual",
      mo.mix_stats(pd.DataFrame({"MOAT": [10.0], "MOTI": [0.0]}),
                   50)["multiple"] == 1.05
      and mo.beta_to(pd.Series([2.004, -4.008]),
                     pd.Series([2.0, -4.0])) == 1.002
      and mo.FEES_PCT == {"MOAT": 0.46, "MOTI": 0.58})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcefin_summary.json")
check("seguros 32,88% finanzas mínimo, imputados 34,93%, cargos 32,19%",
      s["current"]["ins_fin_pct"] == 32.88
      and s["current"]["imp_fin_pct"] == 34.93
      and s["current"]["chg_fin_pct"] == 32.19
      and s["current"]["other_fin_pct"] == 67.12
      and s["current"]["ratio_ins_other"] == 0.49
      and s["current"]["ins_percentile"] == 1.0
      and s["current"]["fin_pce_pct"] == 7.9
      and s["current"]["fin_serv_pct"] == 11.47
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "Seguros <38% finanzas")
check("finanzas identidad exacta y bucket >55% sin SPY, forward 0,15",
      s["current"]["identity_resid_max_bn"] == 0.001
      and s["current"]["corr_forward_spy"] == 0.15
      and s["current"]["ins_max_pct"] == 64.33
      and s["current"]["ins_max_year"] == 1942
      and s["current"]["ins_min_year"] == 2025
      and s["buckets"][3]["spy_years"] == 0
      and s["buckets"][3]["spy_fwd1_median_pct"] is None
      and sum(b["years"] for b in s["buckets"]) == 96)

p = load("structhealthed_summary.json")
check("salud 70,94% del par, educación 29,06%, ratio 2,441",
      p["current"]["health_pair_pct"] == 70.94
      and p["current"]["education_pair_pct"] == 29.06
      and p["current"]["ratio_health_education"] == 2.441
      and p["current"]["health_percentile"] == 66.0
      and p["current"]["health_comm_pct"] == 22.48
      and p["current"]["education_other_pct"] == 15.83
      and p["current"]["pair_total_pct"] == 9.83
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "70–80%")
check("salud +6,89% i.a. tras educación −0,99%, forward SPY 0,158",
      p["current"]["health_yoy_pct"] == 6.89
      and p["current"]["education_yoy_pct"] == -0.99
      and p["current"]["corr_forward_spy"] == 0.158
      and p["current"]["health_max_pct"] == 87.16
      and p["current"]["health_max_year"] == 1975
      and p["buckets"][0]["spy_years"] == 0
      and p["buckets"][3]["spy_years"] == 0
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("chinainternet_summary.json")
check("KWEB 1,051x CAGR 0,38% vs CQQQ 2,76% vs SPY 13,89%, sin GFC",
      c["current"]["kweb"]["multiple"] == 1.051
      and c["current"]["kweb"]["cagr_pct"] == 0.38
      and c["current"]["cqqq"]["cagr_pct"] == 2.76
      and c["current"]["spy"]["cagr_pct"] == 13.89
      and c["current"]["fxi"]["cagr_pct"] == 1.57
      and c["current"]["months"] == 159
      and c["current"]["start"] == "2013-08-01")
check("China: corr 0,87, betas SPY 0,683/0,803, KWEB DD −77,1%",
      c["current"]["corr_kweb_cqqq"] == 0.87
      and c["current"]["beta_kweb_spy"] == 0.683
      and c["current"]["beta_cqqq_spy"] == 0.803
      and c["current"]["kweb"]["max_dd_monthly_pct"] == -77.1
      and c["current"]["cqqq_own_start"] == "2010-01-22"
      and c["current"]["fees_pct"] == {"KWEB": 0.69, "CQQQ": 0.65}
      and c["scenario_grid"][3]["cagr_pct"] == 1.9
      and c["eras"][0]["kweb_pct"] == 95.1)

v = load("widemoat_summary.json")
check("MOAT 4,260x CAGR 13,64% vs MOTI 5,16% vs SPY 13,47%, sin GFC",
      v["current"]["moat"]["multiple"] == 4.26
      and v["current"]["moat"]["cagr_pct"] == 13.64
      and v["current"]["moti"]["cagr_pct"] == 5.16
      and v["current"]["spy"]["cagr_pct"] == 13.47
      and v["current"]["qual"]["cagr_pct"] == 12.9
      and v["current"]["cowz_own"]["cagr_pct"] == 13.13
      and v["current"]["months"] == 136
      and v["current"]["start"] == "2015-07-14"
      and v["current"]["fees_pct"] == {"MOAT": 0.46, "MOTI": 0.58})
check("foso: corr 0,805, betas 1,002/0,79, vol diferencia 10,49%",
      v["current"]["corr_moat_moti"] == 0.805
      and v["current"]["beta_moat_spy"] == 1.002
      and v["current"]["beta_moti_spy"] == 0.79
      and v["current"]["moat"]["vol_pct"] == 16.95
      and v["current"]["moti"]["vol_pct"] == 16.67
      and v["current"]["moat_dist_yield_pct"] == 1.25
      and v["current"]["moti_dist_yield_pct"] == 3.19
      and v["current"]["moat_dist_growth_pct"] == 14.72
      and v["scenario_grid"][3]["cagr_pct"] == 9.47
      and v["eras"][0]["moat_pct"] == 88.4)

# notebooks ola 43
for nb_name in ("finanzas_pce_y_estructuras_salud_educacion.ipynb",
                "china_internet_y_foso_ancho.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 43: todo OK")
sys.exit(1 if FAIL else 0)
