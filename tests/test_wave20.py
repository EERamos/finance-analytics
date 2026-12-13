#!/usr/bin/env python3
"""Tests ola 20: PIB/GDPNow, expectativas Michigan, XLF/XLK ante
tipos, cuota de letras del Tesoro + escalera de duración.
Uso: .venv/bin/python tests/test_wave20.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import gdp_nowcast_regimes as gd
import michigan_expectations as mi
import xlf_xlk_rates as sr
import treasury_bill_share as bs

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("regímenes PIB: fronteras 0/2/3,5 y error nowcast",
      gd.regime_of(-0.1) == "Contracción (<0%)"
      and gd.regime_of(0) == "Débil (0–2%)"
      and gd.regime_of(2) == "Normal (2–3,5%)"
      and gd.regime_of(3.5) == "Fuerte (>3,5%)"
      and gd.nowcast_error(1.51, 4.3) == 2.79)
check("buckets Michigan: fronteras 3/4/5 y error",
      mi.bucket_of(2.9) == "Baja (<3%)"
      and mi.bucket_of(3) == "Moderada (3–4%)"
      and mi.bucket_of(4) == "Alta (4–5%)"
      and mi.bucket_of(5) == "Muy alta (>5%)"
      and mi.forecast_error(3.59, 4.6) == -1.01)
check("beta sintética XLF/XLK: relativo = 2 x Δ10a",
      sr.slope_to(pd.Series([2.0, -4.0, 6.0, -8.0]),
                  pd.Series([1.0, -2.0, 3.0, -4.0])) == 2.0
      and sr.implied_relative(1.257, 1) == 1.26
      and sr.implied_relative(-1.912, -0.5) == 0.96
      and sr.bucket_of(-0.3) == "10a cae >0,25 pp"
      and sr.bucket_of(0.3) == "10a sube >0,25 pp")
check("cuota de letras sintética: 7,118/(7,118+24,500) = 22,51%",
      bs.bill_share(7.117937, 24.499729) == 22.51
      and bs.bucket_of(14) == "Cuota <15%"
      and bs.bucket_of(22.51) == "20–25%"
      and bs.bucket_of(30) == "Cuota >25%")

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

g = load("gdpnow_summary.json")
check("PIB 4,3% anualizado, 2,29% i.a.; GDPNow 1,51%",
      g["current"]["gdp_qoq_ann_pct"] == 4.3
      and g["current"]["gdp_yoy_pct"] == 2.29
      and g["current"]["gdp_asof"] == "2026-07-01"
      and g["current"]["nowcast_pct"] == 1.51
      and g["current"]["nowcast_asof"] == "2026-10-01"
      and g["current"]["indpro_yoy_pct"] == 1.66
      and g["current"]["payems_yoy_pct"] == 0.48)
check("precisión GDPNow MAE 1,38 pp (1,27 sin COVID); regímenes",
      g["accuracy"][3]["mae_pp"] == 1.38
      and g["accuracy"][3]["quarters"] == 61
      and g["accuracy"][4]["mae_pp"] == 1.27
      and g["accuracy"][0]["mae_pp"] == 1.25
      and g["regimes"][0]["spy_fwd4q_median_pct"] == 15.46
      and g["regimes"][0]["quarters_spy"] == 7
      and g["regimes"][3]["spy_fwd4q_median_pct"] == 11.42
      and sum(r["quarters_all"] for r in g["regimes"]) == 315
      and g["current"]["corr_yoy_spy_fwd4q"] == -0.139)

m = load("michigan_summary.json")
check("Michigan espera 4,7% (percentil 86,9) vs IPC 3,73%",
      m["current"]["expected_pct"] == 4.7
      and m["current"]["expected_percentile"] == 86.9
      and m["current"]["cpi_yoy_pct"] == 3.73
      and m["current"]["core_yoy_pct"] == 2.93
      and m["current"]["gap_pp"] == 0.97
      and m["current"]["months"] == 574)
check("sesgo Michigan -0,11 pp, MAE 1,29; bucket alto se pasa",
      m["current"]["bias_pp"] == -0.11
      and m["current"]["mae_pp"] == 1.29
      and m["current"]["corr_exp_realized"] == 0.767
      and m["buckets"][2]["error_median_pp"] == -0.96
      and m["buckets"][3]["realized_median_pct"] == 9.7
      and sum(b["months"] for b in m["buckets"]) == 574
      and m["eras"][3]["error_median_pp"] == -1.2
      and m["scenario_grid"][5]["bucket"] == "Muy alta (>5%)")

s = load("sectorrates_summary.json")
check("XLF 5,103x CAGR 6,01% vs XLK 13,365x 9,73% desde 1998-12",
      s["current"]["xlf"]["multiple"] == 5.103
      and s["current"]["xlf"]["cagr_pct"] == 6.01
      and s["current"]["xlk"]["multiple"] == 13.365
      and s["current"]["xlk"]["cagr_pct"] == 9.73
      and s["current"]["months"] == 335
      and s["current"]["start"] == "1998-12-22")
check("beta relativo 1,257 %/pp, rodante -1,912: signo roto",
      s["current"]["beta_rel_10"] == 1.257
      and s["current"]["beta_roll36"] == -1.912
      and s["current"]["corr_rel_d10"] == 0.042
      and s["current"]["alpha_rel_pct"] == -0.332
      and s["buckets"][3]["rel_median_pct"] == 1.54
      and s["buckets"][0]["rel_median_pct"] == -1.68
      and sum(b["months"] for b in s["buckets"]) == 335
      and s["eras"][2]["beta_rel_10"] == 11.788
      and s["scenario_grid"][-1]["rel_implied_beta_pct"] == 1.26)

b = load("billshare_summary.json")
check("letras 7,12 billones, cuota 22,51% (percentil 33,0)",
      b["current"]["bills_tn"] == 7.12
      and b["current"]["share_pct"] == 22.51
      and b["current"]["share_percentile"] == 33.0
      and b["current"]["total_tn"] == 31.62
      and b["current"]["asof"] == "2026-07-01"
      and b["current"]["share_max_pct"] == 45.81
      and b["current"]["share_min_pct"] == 10.58
      and b["current"]["quarters"] == 306)
check("buckets cuota no monótonos; escalera SHY/IEF/TLT",
      b["buckets"][0]["tlt_minus_shy_fwd4q_median_pct"] == 3.89
      and b["buckets"][1]["tlt_minus_shy_fwd4q_median_pct"] == -7.86
      and sum(x["quarters_all"] for x in b["buckets"]) == 306
      and b["ladder"][0]["cagr_pct"] == 1.97
      and b["ladder"][2]["cagr_pct"] == 3.45
      and b["ladder"][2]["carry_ann_pct"] == 3.45
      and b["ladder"][2]["max_dd_monthly_pct"] == -47.6
      and b["eras"][3]["share_median_pct"] == 14.73
      and b["scenario_grid"][2]["bucket"] == "20–25%")

# notebooks ola 20
for nb_name in ("pib_y_michigan.ipynb",
                "bancos_tecnologia_y_letras.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 20: todo OK")
sys.exit(1 if FAIL else 0)
