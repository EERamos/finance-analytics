#!/usr/bin/env python3
"""Tests ola 44: otros servicios PCE, estructuras energía/
comunicación, China amplia FXI/MCHI, dividendo calidad
DGRW/DGRO.
Uso: .venv/bin/python tests/test_wave44.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_other_detail as po
import structures_power_communication as sp
import china_broad_fxi_mchi as cb
import dividend_quality_dgrw_dgro as dq

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("otros serv. sintético: 363,845/1734,0 = 20,98% y buckets",
      po.share_pct(363.845, 1734.0) == 20.98
      and po.bucket_of(14.99) == "Educación <15% otros serv."
      and po.bucket_of(15) == "15–18%"
      and po.bucket_of(18) == "18–21%"
      and po.bucket_of(21) == "Educación >21% otros serv.")
check("energía sintético: 152,022/179,066 = 84,9% y buckets",
      sp.share_pct(152.022, 179.066) == 84.9
      and sp.bucket_of(69.99) == "Energía <70% energía+comun."
      and sp.bucket_of(70) == "70–80%"
      and sp.bucket_of(80) == "80–84%"
      and sp.bucket_of(84) == "Energía >84% energía+comun.")
check("mezcla FXI sintética: 50/50 de +10% y 0% = +5% mensual",
      cb.mix_stats(pd.DataFrame({"FXI": [10.0], "MCHI": [0.0]}),
                   50)["multiple"] == 1.05
      and cb.beta_to(pd.Series([1.314, -2.628]),
                     pd.Series([2.0, -4.0])) == 0.657
      and cb.FEES_PCT == {"FXI": 0.74, "MCHI": 0.59})
check("mezcla DGRW sintética: 50/50 de +10% y 0% = +5% mensual",
      dq.mix_stats(pd.DataFrame({"DGRW": [10.0], "DGRO": [0.0]}),
                   50)["multiple"] == 1.05
      and dq.beta_to(pd.Series([1.786, -3.572]),
                     pd.Series([2.0, -4.0])) == 0.893
      and dq.FEES_PCT == {"DGRW": 0.28, "DGRO": 0.08})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pceother_summary.json")
check("educación 20,98% otros serv., comunicación 18,45%, resto 43,16%",
      s["current"]["edu_share_pct"] == 20.98
      and s["current"]["comm_share_pct"] == 18.45
      and s["current"]["prof_share_pct"] == 17.41
      and s["current"]["resid_share_pct"] == 43.16
      and s["current"]["ratio_edu_comm"] == 1.137
      and s["current"]["edu_percentile"] == 64.9
      and s["current"]["total_pce_pct"] == 8.31
      and s["current"]["total_serv_pct"] == 12.06
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "18–21%")
check("otros serv.: solo bucket >21% con SPY, forward 0,03",
      s["current"]["corr_forward_spy"] == 0.03
      and s["current"]["edu_max_pct"] == 26.35
      and s["current"]["edu_max_year"] == 2013
      and s["current"]["edu_min_year"] == 1945
      and s["buckets"][0]["spy_years"] == 0
      and s["buckets"][3]["spy_years"] == 32
      and sum(b["years"] for b in s["buckets"]) == 96)

p = load("structpowcomm_summary.json")
check("energía 84,9% del par, comunicación 15,1%, ratio 5,621",
      p["current"]["power_pair_pct"] == 84.9
      and p["current"]["comm_pair_pct"] == 15.1
      and p["current"]["ratio_power_comm"] == 5.621
      and p["current"]["power_percentile"] == 99.0
      and p["current"]["pair_total_pct"] == 18.7
      and p["current"]["power_total_pct"] == 15.88
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "Energía >84% energía+comun.")
check("energía +3,6% i.a., comunicación +1,06%, identidad exacta",
      p["current"]["power_yoy_pct"] == 3.6
      and p["current"]["comm_yoy_pct"] == 1.06
      and p["current"]["corr_forward_spy"] == 0.215
      and p["current"]["identity_resid_max_bn"] == 0.0
      and p["current"]["power_max_year"] == 2014
      and p["current"]["power_min_year"] == 1999
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("chinabroad_summary.json")
check("FXI 1,034x CAGR 0,21% vs MCHI 1,46% vs SPY 13,48%, sin GFC común",
      c["current"]["fxi"]["multiple"] == 1.034
      and c["current"]["fxi"]["cagr_pct"] == 0.21
      and c["current"]["mchi"]["cagr_pct"] == 1.46
      and c["current"]["spy"]["cagr_pct"] == 13.48
      and c["current"]["eem"]["cagr_pct"] == 3.49
      and c["current"]["months"] == 188
      and c["current"]["start"] == "2011-03-31"
      and c["current"]["asof"] == "2026-11-30")
check("China amplia: corr 0,972, betas SPY 0,657/0,681, FXI DD −56,8%",
      c["current"]["corr_fxi_mchi"] == 0.972
      and c["current"]["beta_fxi_spy"] == 0.657
      and c["current"]["beta_mchi_spy"] == 0.681
      and c["current"]["fxi"]["max_dd_monthly_pct"] == -56.8
      and c["current"]["fxi_own_start"] == "2004-10-08"
      and c["current"]["fxi_own"]["cagr_pct"] == 5.05
      and c["current"]["fees_pct"] == {"FXI": 0.74, "MCHI": 0.59}
      and c["scenario_grid"][3]["cagr_pct"] == 0.87)

v = load("divquality_summary.json")
check("DGRW 4,138x CAGR 12,11% vs DGRO 12,29% vs SPY 13,06%, sin GFC",
      v["current"]["dgrw"]["multiple"] == 4.138
      and v["current"]["dgrw"]["cagr_pct"] == 12.11
      and v["current"]["dgro"]["cagr_pct"] == 12.29
      and v["current"]["spy"]["cagr_pct"] == 13.06
      and v["current"]["vig"]["cagr_pct"] == 11.78
      and v["current"]["schd"]["cagr_pct"] == 12.14
      and v["current"]["months"] == 149
      and v["current"]["start"] == "2014-06-12"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"DGRW": 0.28, "DGRO": 0.08})
check("dividendo calidad: corr 0,962, betas 0,893/0,853, yield 1,3/1,92",
      v["current"]["corr_dgrw_dgro"] == 0.962
      and v["current"]["beta_dgrw_spy"] == 0.893
      and v["current"]["beta_dgro_spy"] == 0.853
      and v["current"]["dgrw_dist_yield_pct"] == 1.3
      and v["current"]["dgro_dist_yield_pct"] == 1.92
      and v["current"]["dgrw_dist_growth_pct"] == 6.73
      and v["current"]["dgro_dist_growth_pct"] == 12.62
      and v["scenario_grid"][3]["cagr_pct"] == 12.22)

# notebooks ola 44
for nb_name in ("otros_servicios_pce_y_estructuras_energia_comunicacion.ipynb",
                "china_amplia_y_dividendo_calidad.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 44: todo OK")
sys.exit(1 if FAIL else 0)
