#!/usr/bin/env python3
"""Tests ola 41: transporte PCE vehículo/público,
IP originals directo, agua PHO/FIW,
momentum QMOM/SPMO.
Uso: .venv/bin/python tests/test_wave41.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_transport_detail as tr
import ip_originals_detail as io
import water_pho_fiw as wa
import momentum_qmom_spmo as mm

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("transporte sintético: 398,9/703,3 = 56,72% y buckets",
      tr.share_pct(398.9, 703.3) == 56.72
      and tr.bucket_of(49.99) == "Vehículo <50% transporte"
      and tr.bucket_of(50) == "50–60%"
      and tr.bucket_of(60) == "60–70%"
      and tr.bucket_of(70) == "Vehículo >70% transporte")
check("originals sintético: 120,121/1932,735 = 6,22% y buckets",
      io.share_pct(120.121, 1932.735) == 6.22
      and io.bucket_of(9.99) == "Originals <10% IP"
      and io.bucket_of(10) == "10–20%"
      and io.bucket_of(20) == "20–30%"
      and io.bucket_of(30) == "Originals >30% IP")
check("mezcla PHO sintética: 50/50 de +10% y 0% = +5% mensual",
      wa.mix_stats(pd.DataFrame({"PHO": [10.0], "FIW": [0.0]}),
                   50)["multiple"] == 1.05
      and wa.beta_to(pd.Series([2.116, -4.232]),
                     pd.Series([2.0, -4.0])) == 1.058
      and wa.FEES_PCT == {"PHO": 0.59, "FIW": 0.50})
check("mezcla QMOM sintética: 50/50 de +10% y 0% = +5% mensual",
      mm.mix_stats(pd.DataFrame({"QMOM": [10.0], "SPMO": [0.0]}),
                   50)["multiple"] == 1.05
      and mm.beta_to(pd.Series([2.268, -4.536]),
                     pd.Series([2.0, -4.0])) == 1.134
      and mm.FEES_PCT == {"QMOM": 0.28, "SPMO": 0.13})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcetransport_summary.json")
check("vehículo 56,72% transporte, público 43,28%, mantenimiento 71,14%",
      s["current"]["vehicle_total_pct"] == 56.72
      and s["current"]["public_total_pct"] == 43.28
      and s["current"]["maint_vehicle_pct"] == 71.14
      and s["current"]["air_public_pct"] == 63.74
      and s["current"]["ratio_vehicle_public"] == 1.311
      and s["current"]["vehicle_percentile"] == 28.9
      and s["current"]["total_pce_pct"] == 3.37
      and s["current"]["parts_sum_bn"] == s["current"]["total_bn"]
      and s["current"]["vehicle_parts_sum_bn"] == s["current"]["vehicle_bn"]
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "50–60%")
check("transporte anual no anuncia: forward SPY −0,253, >70% un año",
      s["current"]["corr_forward_spy"] == -0.253
      and s["current"]["vehicle_max_pct"] == 75.57
      and s["current"]["vehicle_max_year"] == 2020
      and s["current"]["vehicle_min_year"] == 1943
      and s["buckets"][0]["spy_fwd1_median_pct"] is None
      and s["buckets"][3]["years"] == 1
      and sum(b["years"] for b in s["buckets"]) == 96)

p = load("iporiginals_summary.json")
check("originals 6,22% IP mínimo, software 43,24%, I+D 50,54%",
      p["current"]["orig_iptot_pct"] == 6.22
      and p["current"]["soft_iptot_pct"] == 43.24
      and p["current"]["rd_iptot_pct"] == 50.54
      and p["current"]["orig_percentile"] == 0.4
      and p["current"]["ratio_orig_soft"] == 0.144
      and p["current"]["parts_sum_bn"] == p["current"]["iptot_bn"]
      and p["current"]["bucket_now"] == "Originals <10% IP")
check("originals +4,94% i.a. tras software, forward SPY 0,027",
      p["current"]["orig_yoy_pct"] == 4.94
      and p["current"]["soft_yoy_pct"] == 9.57
      and p["current"]["corr_forward_spy"] == 0.027
      and p["current"]["orig_max_pct"] == 34.24
      and p["buckets"][2]["spy_fwd4_median_pct"] is None
      and sum(b["quarters"] for b in p["buckets"]) == 267)

c = load("water_summary.json")
check("PHO 4,192x CAGR 7,63% vs FIW 10,08% vs SPY 10,35% vs XLU 7,49%",
      c["current"]["pho"]["multiple"] == 4.192
      and c["current"]["pho"]["cagr_pct"] == 7.63
      and c["current"]["fiw"]["cagr_pct"] == 10.08
      and c["current"]["spy"]["cagr_pct"] == 10.35
      and c["current"]["xlu"]["cagr_pct"] == 7.49
      and c["current"]["months"] == 234
      and c["current"]["start"] == "2007-05-11")
check("agua: corr 0,974, betas SPY 1,058/1,039, PHO propio DD −50,3%",
      c["current"]["corr_pho_fiw"] == 0.974
      and c["current"]["beta_pho_spy"] == 1.058
      and c["current"]["beta_fiw_spy"] == 1.039
      and c["current"]["pho"]["max_dd_monthly_pct"] == -50.3
      and c["current"]["pho_own_start"] == "2005-12-06"
      and c["current"]["fees_pct"] == {"PHO": 0.59, "FIW": 0.5}
      and c["scenario_grid"][3]["cagr_pct"] == 8.87
      and c["eras"][0]["spy_pct"] == 5.1)

v = load("momentumq_summary.json")
check("QMOM 2,960x CAGR 10,45% vs SPMO 16,98% vs SPY 14,23%, sin GFC",
      v["current"]["qmom"]["multiple"] == 2.96
      and v["current"]["qmom"]["cagr_pct"] == 10.45
      and v["current"]["spmo"]["cagr_pct"] == 16.98
      and v["current"]["spy"]["cagr_pct"] == 14.23
      and v["current"]["mtum"]["cagr_pct"] == 13.59
      and v["current"]["months"] == 131
      and v["current"]["start"] == "2015-12-02"
      and v["current"]["fees_pct"] == {"QMOM": 0.28, "SPMO": 0.13})
check("momentum: corr 0,751, betas 1,134/1,004, QMOM dist irregular",
      v["current"]["corr_qmom_spmo"] == 0.751
      and v["current"]["beta_qmom_spy"] == 1.134
      and v["current"]["beta_spmo_spy"] == 1.004
      and v["current"]["qmom"]["vol_pct"] == 21.77
      and v["current"]["spmo"]["vol_pct"] == 17.92
      and v["current"]["qmom_dist_yield_pct"] == 0.55
      and v["current"]["spmo_dist_yield_pct"] == 0.89
      and v["current"]["qmom_dist_growth_pct"] == -21.4
      and v["scenario_grid"][3]["cagr_pct"] == 13.96
      and v["eras"][0]["qmom_pct"] == 37.7)

# notebooks ola 41
for nb_name in ("transporte_pce_y_ip_originals.ipynb",
                "agua_y_momentum_cuantitativo.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 41: todo OK")
sys.exit(1 if FAIL else 0)
