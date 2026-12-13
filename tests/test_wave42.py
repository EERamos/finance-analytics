#!/usr/bin/env python3
"""Tests ola 42: recreación PCE bienes/servicios,
estructuras oficina/alojamiento, energía limpia
PBW/QCLN, multifactor GSLC/LRGF.
Uso: .venv/bin/python tests/test_wave42.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_recreation_detail as rc
import structures_office_lodging as of
import clean_energy_pbw_qcln as cl
import multifactor_gslc_lrgf as ml

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("recreación sintético: 767,0/1629,1 = 47,08% y buckets",
      rc.share_pct(767.0, 1629.1) == 47.08
      and rc.bucket_of(41.99) == "Bienes <42% recreación"
      and rc.bucket_of(42) == "42–47%"
      and rc.bucket_of(47) == "47–52%"
      and rc.bucket_of(52) == "Bienes >52% recreación")
check("oficina sintético: 119,932/151,361 = 79,24% y buckets",
      of.share_pct(119.932, 151.361) == 79.24
      and of.bucket_of(64.99) == "Oficina <65% of.+aloj."
      and of.bucket_of(65) == "65–75%"
      and of.bucket_of(75) == "75–82%"
      and of.bucket_of(82) == "Oficina >82% of.+aloj.")
check("mezcla PBW sintética: 50/50 de +10% y 0% = +5% mensual",
      cl.mix_stats(pd.DataFrame({"PBW": [10.0], "QCLN": [0.0]}),
                   50)["multiple"] == 1.05
      and cl.beta_to(pd.Series([3.314, -6.628]),
                     pd.Series([2.0, -4.0])) == 1.657
      and cl.FEES_PCT == {"PBW": 0.63, "QCLN": 0.59})
check("mezcla GSLC sintética: 50/50 de +10% y 0% = +5% mensual",
      ml.mix_stats(pd.DataFrame({"GSLC": [10.0], "LRGF": [0.0]}),
                   50)["multiple"] == 1.05
      and ml.beta_to(pd.Series([1.956, -3.912]),
                     pd.Series([2.0, -4.0])) == 0.978
      and ml.FEES_PCT == {"GSLC": 0.09, "LRGF": 0.08})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcerecgoods_summary.json")
check("bienes 47,08% recreación, servicios 52,92%, total 7,29% PCE",
      s["current"]["goods_total_pct"] == 47.08
      and s["current"]["serv_total_pct"] == 52.92
      and s["current"]["ratio_goods_serv"] == 0.89
      and s["current"]["goods_percentile"] == 40.2
      and s["current"]["total_pce_pct"] == 7.29
      and s["current"]["goods_dur_pct"] == 31.58
      and s["current"]["serv_serv_pct"] == 5.6
      and s["current"]["asof"] == "2026-09-30"
      and s["current"]["bucket_now"] == "47–52%")
check("recreación no anuncia: forward SPY −0,169, >52% recesión 40%",
      s["current"]["corr_forward_spy"] == -0.169
      and s["current"]["corr_forward_gdp"] == 0.103
      and s["current"]["goods_max_pct"] == 59.15
      and s["current"]["goods_min_pct"] == 39.71
      and s["buckets"][3]["recession_share_pct"] == 40.0
      and s["buckets"][3]["spy_quarters"] == 4
      and sum(b["quarters"] for b in s["buckets"]) == 267)

p = load("structoffice_summary.json")
check("oficina 79,24% del par, alojamiento 20,76%, ratio 3,816",
      p["current"]["office_pair_pct"] == 79.24
      and p["current"]["lodging_pair_pct"] == 20.76
      and p["current"]["ratio_office_lodging"] == 3.816
      and p["current"]["office_percentile"] == 72.2
      and p["current"]["office_comm_pct"] == 40.38
      and p["current"]["lodging_other_pct"] == 18.19
      and p["current"]["pair_total_pct"] == 15.81
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "75–82%")
check("oficina +13,76% i.a. tras alojamiento −0,59%, forward SPY 0,089",
      p["current"]["office_yoy_pct"] == 13.76
      and p["current"]["lodging_yoy_pct"] == -0.59
      and p["current"]["corr_forward_spy"] == 0.089
      and p["current"]["office_max_pct"] == 85.97
      and p["current"]["office_max_year"] == 1977
      and p["buckets"][3]["spy_years"] == 1
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("cleanpbw_summary.json")
check("PBW 0,341x CAGR −5,30% vs QCLN 4,30% vs SPY 10,70%, con GFC",
      c["current"]["pbw"]["multiple"] == 0.341
      and c["current"]["pbw"]["cagr_pct"] == -5.3
      and c["current"]["qcln"]["cagr_pct"] == 4.3
      and c["current"]["spy"]["cagr_pct"] == 10.7
      and c["current"]["icln_own"]["cagr_pct"] == -4.53
      and c["current"]["months"] == 237
      and c["current"]["start"] == "2007-02-14")
check("limpia: corr 0,953, betas SPY 1,657/1,597, PBW propio DD −85,6%",
      c["current"]["corr_pbw_qcln"] == 0.953
      and c["current"]["beta_pbw_spy"] == 1.657
      and c["current"]["beta_qcln_spy"] == 1.597
      and c["current"]["pbw"]["max_dd_monthly_pct"] == -85.6
      and c["current"]["pbw_own_start"] == "2005-03-03"
      and c["current"]["icln_own_start"] == "2008-06-25"
      and c["current"]["fees_pct"] == {"PBW": 0.63, "QCLN": 0.59}
      and c["scenario_grid"][3]["cagr_pct"] == -0.46
      and c["eras"][0]["pbw_pct"] == -76.7)

v = load("multifactor_summary.json")
check("GSLC 4,180x CAGR 13,66% vs LRGF 12,85% vs SPY 14,59%, sin GFC",
      v["current"]["gslc"]["multiple"] == 4.18
      and v["current"]["gslc"]["cagr_pct"] == 13.66
      and v["current"]["lrgf"]["cagr_pct"] == 12.85
      and v["current"]["spy"]["cagr_pct"] == 14.59
      and v["current"]["qual"]["cagr_pct"] == 13.8
      and v["current"]["months"] == 134
      and v["current"]["start"] == "2015-09-21"
      and v["current"]["fees_pct"] == {"GSLC": 0.09, "LRGF": 0.08})
check("multifactor: corr 0,982, betas 0,978/0,987, vol diferencia 2,86%",
      v["current"]["corr_gslc_lrgf"] == 0.982
      and v["current"]["beta_gslc_spy"] == 0.978
      and v["current"]["beta_lrgf_spy"] == 0.987
      and v["current"]["gslc"]["vol_pct"] == 14.74
      and v["current"]["lrgf"]["vol_pct"] == 15.11
      and v["current"]["gslc_dist_yield_pct"] == 1.09
      and v["current"]["lrgf_dist_yield_pct"] == 1.15
      and v["current"]["gslc_dist_growth_pct"] == 9.64
      and v["scenario_grid"][3]["cagr_pct"] == 13.27
      and v["eras"][0]["gslc_pct"] == 76.6)

# notebooks ola 42
for nb_name in ("recreacion_pce_y_estructuras_oficina.ipynb",
                "energia_limpia_y_multifactor.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 42: todo OK")
sys.exit(1 if FAIL else 0)
