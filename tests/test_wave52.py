#!/usr/bin/env python3
"""Tests ola 52: médicos PCE precio/volumen,
salud/manufactura, EWW/FLMX, REGL/VYM.
Uso: .venv/bin/python tests/test_wave52.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_physicians_price_volume as phy
import structures_health_manufacturing as shm
import mexico_eww_flmx as mex
import dividend_regl_vym as rgv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("médicos sintético: cuota, buckets y descomposición log",
      phy.share_pct(27.0, 100) == 27.0
      and phy.bucket_of(1.99) == "Precio médicos <2% i.a."
      and phy.bucket_of(2) == "2–4%"
      and phy.bucket_of(4) == "4–6%"
      and phy.bucket_of(6) == "Precio médicos >6% i.a."
      and phy.decomp(pd.Series({2019: 100.0, 2025: 140.6}),
                     pd.Series({2019: 100.0, 2025: 109.6}),
                     pd.Series({2019: 100.0, 2025: 128.2}),
                     2019, 2025)["price_share_log_pct"] == 26.9)
check("salud sintético: 76,21/100 = 76,21% y buckets",
      shm.share_pct(76.21, 100) == 76.21
      and shm.bucket_of(59.99) == "Manufactura <60% salud+manuf."
      and shm.bucket_of(60) == "60–75%"
      and shm.bucket_of(75) == "75–85%"
      and shm.bucket_of(85) == "Manufactura >85% salud+manuf.")
check("mezcla EWW sintética: 50/50 de +10% y 0% = +5% mensual",
      mex.mix_stats(pd.DataFrame({"EWW": [10.0], "FLMX": [0.0]}),
                    50)["multiple"] == 1.05
      and mex.beta_to(pd.Series([1.824, -3.648]),
                      pd.Series([2.0, -4.0])) == 0.912
      and mex.FEES_PCT == {"EWW": 0.50, "FLMX": 0.19})
check("mezcla REGL sintética: 50/50 de +10% y 0% = +5% mensual",
      rgv.mix_stats(pd.DataFrame({"REGL": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and rgv.beta_to(pd.Series([1.598, -3.196]),
                      pd.Series([2.0, -4.0])) == 0.799
      and rgv.FEES_PCT == {"REGL": 0.40, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcephysicians_summary.json")
check("médicos 839,2 miles M, 4,02% PCE, nominal +5,79% = precio +1,50% + volumen +4,23%",
      s["current"]["phys_bn"] == 839.2
      and s["current"]["phys_pce_pct"] == 4.02
      and s["current"]["phys_health_pct"] == 23.51
      and s["current"]["phys_yoy_pct"] == 5.79
      and s["current"]["price_yoy_pct"] == 1.5
      and s["current"]["qty_yoy_pct"] == 4.23
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "Precio médicos <2% i.a.")
check("desde 2019 ×1,406 precio 27,0% volumen 73,0%; hospitales precio 52,3%",
      s["current"]["since"]["2019"]["nominal_multiple"] == 1.406
      and s["current"]["since"]["2019"]["price_share_log_pct"] == 27.0
      and s["current"]["since"]["2019"]["qty_share_log_pct"] == 73.0
      and s["current"]["since"]["2000"]["price_share_log_pct"] == 25.0
      and s["current"]["hosp_since"]["2019"]["price_share_log_pct"] == 52.3
      and s["current"]["nursing_bn"] == 267.4
      and s["current"]["corr_forward_spy"] == 0.178
      and s["current"]["price_max_year"] == 1975
      and sum(b["years"] for b in s["buckets"]) == 95
      and "CCXIX" in s["meta"]["note"])

p = load("structhealthmanuf_summary.json")
check("manufactura 76,21% del par, salud 23,79%, ratio 3,203, p67,0",
      p["current"]["manuf_pair_pct"] == 76.21
      and p["current"]["health_pair_pct"] == 23.79
      and p["current"]["ratio_manuf_health"] == 3.203
      and p["current"]["manuf_percentile"] == 67.0
      and p["current"]["pair_total_pct"] == 29.3
      and p["current"]["manuf_total_pct"] == 22.33
      and p["current"]["health_comm_pct"] == 22.48
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "75–85%")
check("manufactura −12,14% i.a., salud +6,89%, par nuevo declarado",
      p["current"]["manuf_yoy_pct"] == -12.14
      and p["current"]["health_yoy_pct"] == 6.89
      and p["current"]["total_yoy_pct"] == -1.15
      and p["current"]["corr_forward_spy"] == 0.204
      and p["current"]["manuf_max_year"] == 1945
      and p["current"]["manuf_min_year"] == 2004
      and "salud/manufactura nuevo" in p["meta"]["note"]
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("mexico_summary.json")
check("EWW 1,876x CAGR 7,24% vs FLMX 7,20% vs SPY 13,70%, sin GFC",
      c["current"]["eww"]["multiple"] == 1.876
      and c["current"]["eww"]["cagr_pct"] == 7.24
      and c["current"]["flmx"]["cagr_pct"] == 7.2
      and c["current"]["spy"]["cagr_pct"] == 13.7
      and c["current"]["ewm_start"] == "1996-03-18"
      and c["current"]["months"] == 108
      and c["current"]["start"] == "2017-11-06"
      and c["current"]["asof"] == "2026-11-30")
check("México: corr 0,993, betas SPY 0,912/0,917, yield 3,51/4,12, EWM Malasia",
      c["current"]["corr_eww_flmx"] == 0.993
      and c["current"]["beta_eww_spy"] == 0.912
      and c["current"]["beta_flmx_spy"] == 0.917
      and c["current"]["eww"]["max_dd_monthly_pct"] == -43.8
      and c["current"]["flmx"]["max_dd_monthly_pct"] == -43.3
      and c["current"]["eww_own_start"] == "1996-03-18"
      and c["current"]["eww_own"]["max_dd_monthly_pct"] == -61.2
      and c["current"]["eww_dist_yield_pct"] == 3.51
      and c["current"]["flmx_dist_yield_pct"] == 4.12
      and c["current"]["fees_pct"] == {"EWW": 0.5, "FLMX": 0.19}
      and "EWM es Malasia" in c["meta"]["note"]
      and c["scenario_grid"][3]["cagr_pct"] == 7.23)

v = load("reglvym_summary.json")
check("REGL 2,941x CAGR 9,61% vs VYM 10,61% vs SPY 13,04%, sin GFC",
      v["current"]["regl"]["multiple"] == 2.941
      and v["current"]["regl"]["cagr_pct"] == 9.61
      and v["current"]["vym"]["cagr_pct"] == 10.61
      and v["current"]["spy"]["cagr_pct"] == 13.04
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 141
      and v["current"]["start"] == "2015-02-05"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"REGL": 0.4, "VYM": 0.04})
check("REGL/VYM: corr 0,912, betas 0,799/0,818, DD −24,5/−24,0, yield 2,25/2,35",
      v["current"]["corr_regl_vym"] == 0.912
      and v["current"]["beta_regl_spy"] == 0.799
      and v["current"]["beta_vym_spy"] == 0.818
      and v["current"]["regl"]["max_dd_monthly_pct"] == -24.5
      and v["current"]["vym"]["max_dd_monthly_pct"] == -24.0
      and v["current"]["vym_own_start"] == "2006-11-16"
      and v["current"]["vym_own"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["regl_dist_yield_pct"] == 2.25
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["regl_dist_growth_pct"] == 16.94
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 10.16)

# rutas limpias: landings enlazan a anclas existentes
html = (ROOT / "docs" / "index.html").read_text()
for landing, anchors in (
        ("macro/index.html", ["pce-medicos-detalle",
                              "estructuras-salud-manufactura",
                              "pce-hospitales-detalle"]),
        ("estrategias/index.html", ["mexico-eww-flmx", "regl-vym",
                                    "rdvy-vym"])):
    txt = (ROOT / "docs" / landing).read_text()
    check(f"landing {landing}: anclas vivas + disclaimer",
          all(f'href="../#{a}"' in txt and f'id="{a}"' in html
              for a in anchors)
          and "no asesoramiento" in txt
          and 'href="../style.css"' in txt)

# notebooks ola 52
for nb_name in ("medicos_pce_y_estructuras_salud_manufactura.ipynb",
                "mexico_eww_flmx_y_regl_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 52: todo OK")
sys.exit(1 if FAIL else 0)
