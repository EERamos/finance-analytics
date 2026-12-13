#!/usr/bin/env python3
"""Tests ola 51: hospitales PCE precio/volumen,
alojamiento/manufactura, EWT/FLTW, RDVY/VYM.
Uso: .venv/bin/python tests/test_wave51.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_hospitals_price_volume as hos
import structures_lodging_manufacturing as ldm
import taiwan_ewt_fltw as tai
import dividend_rdvy_vym as rdv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("hospitales sintético: cuota, buckets y descomposición log",
      hos.share_pct(52.3, 100) == 52.3
      and hos.bucket_of(1.99) == "Precio hosp. <2% i.a."
      and hos.bucket_of(2) == "2–4%"
      and hos.bucket_of(4) == "4–6%"
      and hos.bucket_of(6) == "Precio hosp. >6% i.a."
      and hos.decomp(pd.Series({2019: 100.0, 2025: 141.4}),
                     pd.Series({2019: 100.0, 2025: 119.9}),
                     pd.Series({2019: 100.0, 2025: 118.0}),
                     2019, 2025)["price_share_log_pct"] == 52.4)
check("alojamiento sintético: 87,18/100 = 87,18% y buckets",
      ldm.share_pct(87.18, 100) == 87.18
      and ldm.bucket_of(59.99) == "Manufactura <60% aloj.+manuf."
      and ldm.bucket_of(60) == "60–75%"
      and ldm.bucket_of(75) == "75–85%"
      and ldm.bucket_of(85) == "Manufactura >85% aloj.+manuf.")
check("mezcla EWT sintética: 50/50 de +10% y 0% = +5% mensual",
      tai.mix_stats(pd.DataFrame({"EWT": [10.0], "FLTW": [0.0]}),
                    50)["multiple"] == 1.05
      and tai.beta_to(pd.Series([1.982, -3.964]),
                      pd.Series([2.0, -4.0])) == 0.991
      and tai.FEES_PCT == {"EWT": 0.59, "FLTW": 0.19})
check("mezcla RDVY sintética: 50/50 de +10% y 0% = +5% mensual",
      rdv.mix_stats(pd.DataFrame({"RDVY": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and rdv.beta_to(pd.Series([2.172, -4.344]),
                      pd.Series([2.0, -4.0])) == 1.086
      and rdv.FEES_PCT == {"RDVY": 0.47, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcehospitals_summary.json")
check("hospitales 1.612,0 miles M, 7,72% PCE, nominal +7,05% = precio +3,26% + volumen +3,67%",
      s["current"]["hosp_bn"] == 1612.0
      and s["current"]["hosp_pce_pct"] == 7.72
      and s["current"]["hosp_health_pct"] == 45.17
      and s["current"]["hosp_yoy_pct"] == 7.05
      and s["current"]["price_yoy_pct"] == 3.26
      and s["current"]["qty_yoy_pct"] == 3.67
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "2–4%")
check("desde 2019 ×1,414 precio 52,3% volumen 47,7%; médicos precio 27,0%",
      s["current"]["since"]["2019"]["nominal_multiple"] == 1.414
      and s["current"]["since"]["2019"]["price_share_log_pct"] == 52.3
      and s["current"]["since"]["2019"]["qty_share_log_pct"] == 47.7
      and s["current"]["since"]["2000"]["price_share_log_pct"] == 50.8
      and s["current"]["phys_since"]["2019"]["price_share_log_pct"] == 27.0
      and s["current"]["nursing_bn"] == 267.4
      and s["current"]["corr_forward_spy"] == -0.041
      and s["current"]["qty_min_year"] == 2020
      and sum(b["years"] for b in s["buckets"]) == 95
      and "CLXXI" in s["meta"]["note"])

p = load("structlodgmanuf_summary.json")
check("manufactura 87,18% del par, alojamiento 12,82%, ratio 6,802, p76,3",
      p["current"]["manuf_pair_pct"] == 87.18
      and p["current"]["lodging_pair_pct"] == 12.82
      and p["current"]["ratio_manuf_lodging"] == 6.802
      and p["current"]["manuf_percentile"] == 76.3
      and p["current"]["pair_total_pct"] == 25.61
      and p["current"]["manuf_total_pct"] == 22.33
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "Manufactura >85% aloj.+manuf.")
check("manufactura −12,14% i.a., alojamiento −0,59%, pivote comercial declarado",
      p["current"]["manuf_yoy_pct"] == -12.14
      and p["current"]["lodging_yoy_pct"] == -0.59
      and p["current"]["total_yoy_pct"] == -1.15
      and p["current"]["corr_forward_spy"] == 0.337
      and p["current"]["manuf_max_year"] == 1947
      and p["current"]["manuf_min_year"] == 2007
      and "comercial/manufactura ya en" in p["meta"]["note"]
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("taiwan_summary.json")
check("EWT 3,984x CAGR 16,77% vs FLTW 17,32% vs SPY 13,68%, sin GFC",
      c["current"]["ewt"]["multiple"] == 3.984
      and c["current"]["ewt"]["cagr_pct"] == 16.77
      and c["current"]["fltw"]["cagr_pct"] == 17.32
      and c["current"]["spy"]["cagr_pct"] == 13.68
      and c["current"]["ewj_start"] == "1996-03-18"
      and c["current"]["months"] == 107
      and c["current"]["start"] == "2017-12-18"
      and c["current"]["asof"] == "2026-11-30")
check("Taiwán: corr 0,995, betas SPY 0,991/0,996, yield 3,42/2,07",
      c["current"]["corr_ewt_fltw"] == 0.995
      and c["current"]["beta_ewt_spy"] == 0.991
      and c["current"]["beta_fltw_spy"] == 0.996
      and c["current"]["ewt"]["max_dd_monthly_pct"] == -37.5
      and c["current"]["fltw"]["max_dd_monthly_pct"] == -36.5
      and c["current"]["ewt_own_start"] == "2000-06-23"
      and c["current"]["ewt_own"]["max_dd_monthly_pct"] == -60.3
      and c["current"]["ewt_dist_yield_pct"] == 3.42
      and c["current"]["fltw_dist_yield_pct"] == 2.07
      and c["current"]["fees_pct"] == {"EWT": 0.59, "FLTW": 0.19}
      and "EWJ contraste regional" in c["meta"]["note"]
      and c["scenario_grid"][3]["cagr_pct"] == 17.05)

v = load("rdvyvym_summary.json")
check("RDVY 4,97x CAGR 13,31% vs VYM 11,28% vs SPY 13,52%, sin GFC",
      v["current"]["rdvy"]["multiple"] == 4.97
      and v["current"]["rdvy"]["cagr_pct"] == 13.31
      and v["current"]["vym"]["cagr_pct"] == 11.28
      and v["current"]["spy"]["cagr_pct"] == 13.52
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 154
      and v["current"]["start"] == "2014-01-07"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"RDVY": 0.47, "VYM": 0.04})
check("RDVY/VYM: corr 0,914, betas 1,086/0,821, DD −28,3/−24,0, yield 0,92/2,35",
      v["current"]["corr_rdvy_vym"] == 0.914
      and v["current"]["beta_rdvy_spy"] == 1.086
      and v["current"]["beta_vym_spy"] == 0.821
      and v["current"]["rdvy"]["max_dd_monthly_pct"] == -28.3
      and v["current"]["vym"]["max_dd_monthly_pct"] == -24.0
      and v["current"]["vym_own_start"] == "2006-11-16"
      and v["current"]["vym_own"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["rdvy_dist_yield_pct"] == 0.92
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["rdvy_dist_growth_pct"] == 10.9
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 12.37)

# rutas limpias: landings enlazan a anclas existentes
html = (ROOT / "docs" / "index.html").read_text()
for landing, anchors in (
        ("macro/index.html", ["pce-hospitales-detalle",
                              "estructuras-alojamiento-manufactura",
                              "pce-seguro-salud-detalle"]),
        ("estrategias/index.html", ["taiwan-ewt-fltw", "rdvy-vym",
                                    "fvd-vym"])):
    txt = (ROOT / "docs" / landing).read_text()
    check(f"landing {landing}: anclas vivas + disclaimer",
          all(f'href="../#{a}"' in txt and f'id="{a}"' in html
              for a in anchors)
          and "no asesoramiento" in txt
          and 'href="../style.css"' in txt)

# notebooks ola 51
for nb_name in ("hospitales_pce_y_estructuras_alojamiento_manufactura.ipynb",
                "taiwan_ewt_fltw_y_rdvy_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 51: todo OK")
sys.exit(1 if FAIL else 0)
