#!/usr/bin/env python3
"""Tests ola 53: residencias PCE precio/volumen,
educación/manufactura, EWS/ASEA, SMDV/VYM.
Uso: .venv/bin/python tests/test_wave53.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_nursing_price_volume as phy
import structures_education_manufacturing as shm
import singapore_ews_asea as mex
import dividend_smdv_vym as rgv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("residencias sintético: cuota, buckets y descomposición log",
      phy.share_pct(27.0, 100) == 27.0
      and phy.bucket_of(1.99) == "Precio residencias <2% i.a."
      and phy.bucket_of(2) == "2–4%"
      and phy.bucket_of(4) == "4–6%"
      and phy.bucket_of(6) == "Precio residencias >6% i.a."
      and phy.decomp(pd.Series({2019: 100.0, 2025: 140.6}),
                     pd.Series({2019: 100.0, 2025: 109.6}),
                     pd.Series({2019: 100.0, 2025: 128.2}),
                     2019, 2025)["price_share_log_pct"] == 26.9)
check("educación sintético: 88,66/100 = 88,66% y buckets",
      shm.share_pct(88.66, 100) == 88.66
      and shm.bucket_of(59.99) == "Manufactura <60% educación+manuf."
      and shm.bucket_of(60) == "60–75%"
      and shm.bucket_of(75) == "75–85%"
      and shm.bucket_of(85) == "Manufactura >85% educación+manuf.")
check("mezcla EWS sintética: 50/50 de +10% y 0% = +5% mensual",
      mex.mix_stats(pd.DataFrame({"EWS": [10.0], "ASEA": [0.0]}),
                    50)["multiple"] == 1.05
      and mex.beta_to(pd.Series([1.708, -3.416]),
                      pd.Series([2.0, -4.0])) == 0.854
      and mex.FEES_PCT == {"EWS": 0.50, "ASEA": 0.65})
check("mezcla SMDV sintética: 50/50 de +10% y 0% = +5% mensual",
      rgv.mix_stats(pd.DataFrame({"SMDV": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and rgv.beta_to(pd.Series([1.53, -3.06]),
                      pd.Series([2.0, -4.0])) == 0.765
      and rgv.FEES_PCT == {"SMDV": 0.40, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcenursing_summary.json")
check("residencias 267,4 miles M, 1,28% PCE, nominal +7,52% = precio +3,35% + volumen +4,04%",
      s["current"]["nurs_bn"] == 267.4
      and s["current"]["nurs_pce_pct"] == 1.28
      and s["current"]["nurs_health_pct"] == 7.49
      and s["current"]["nurs_yoy_pct"] == 7.52
      and s["current"]["price_yoy_pct"] == 3.35
      and s["current"]["qty_yoy_pct"] == 4.04
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "2–4%")
check("desde 2019 ×1,357 precio 69,2% volumen 30,8%; hospitales precio 52,3%",
      s["current"]["since"]["2019"]["nominal_multiple"] == 1.357
      and s["current"]["since"]["2019"]["price_share_log_pct"] == 69.2
      and s["current"]["since"]["2019"]["qty_share_log_pct"] == 30.8
      and s["current"]["since"]["2000"]["price_share_log_pct"] == 70.5
      and s["current"]["hosp_since"]["2019"]["price_share_log_pct"] == 52.3
      and s["current"]["nursing_bn"] == 267.4
      and s["current"]["corr_forward_spy"] == 0.043
      and s["current"]["price_max_year"] == 1947
      and s["current"]["qty_min_year"] == 2020
      and sum(b["years"] for b in s["buckets"]) == 95
      and "CCXXIII" in s["meta"]["note"])

p = load("structeducmanuf_summary.json")
check("manufactura 88,66% del par, educación 11,34%, ratio 7,818, p71,1",
      p["current"]["manuf_pair_pct"] == 88.66
      and p["current"]["educ_pair_pct"] == 11.34
      and p["current"]["ratio_manuf_educ"] == 7.818
      and p["current"]["manuf_percentile"] == 71.1
      and p["current"]["pair_total_pct"] == 25.19
      and p["current"]["manuf_total_pct"] == 22.33
      and p["current"]["educ_other_pct"] == 15.83
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "Manufactura >85% educación+manuf.")
check("manufactura −12,14% i.a., educación −0,99%, par nuevo declarado",
      p["current"]["manuf_yoy_pct"] == -12.14
      and p["current"]["educ_yoy_pct"] == -0.99
      and p["current"]["total_yoy_pct"] == -1.15
      and p["current"]["corr_forward_spy"] == 0.239
      and p["current"]["manuf_max_year"] == 1943
      and p["current"]["manuf_min_year"] == 1932
      and "educación/manufactura nuevo" in p["meta"]["note"]
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("singapore_summary.json")
check("EWS 2,048x CAGR 4,65% vs ASEA 4,60% vs SPY 13,40%, sin GFC",
      c["current"]["ews"]["multiple"] == 2.048
      and c["current"]["ews"]["cagr_pct"] == 4.65
      and c["current"]["asea"]["cagr_pct"] == 4.6
      and c["current"]["spy"]["cagr_pct"] == 13.4
      and c["current"]["months"] == 189
      and c["current"]["start"] == "2011-02-17"
      and c["current"]["asof"] == "2026-11-30")
check("Singapur: corr 0,876, betas SPY 0,854/0,750, yield 4,33/4,24, FLSG no existe",
      c["current"]["corr_ews_asea"] == 0.876
      and c["current"]["beta_ews_spy"] == 0.854
      and c["current"]["beta_asea_spy"] == 0.75
      and c["current"]["ews"]["max_dd_monthly_pct"] == -32.1
      and c["current"]["asea"]["max_dd_monthly_pct"] == -35.0
      and c["current"]["ews_own_start"] == "1996-03-18"
      and c["current"]["ews_own"]["max_dd_monthly_pct"] == -74.5
      and c["current"]["ews_dist_yield_pct"] == 4.33
      and c["current"]["asea_dist_yield_pct"] == 4.24
      and c["current"]["fees_pct"] == {"EWS": 0.5, "ASEA": 0.65}
      and "FLSG no existe" in c["meta"]["note"]
      and c["scenario_grid"][3]["cagr_pct"] == 4.72)

v = load("smdvvym_summary.json")
check("SMDV 2,352x CAGR 7,55% vs VYM 10,61% vs SPY 13,04%, sin GFC",
      v["current"]["smdv"]["multiple"] == 2.352
      and v["current"]["smdv"]["cagr_pct"] == 7.55
      and v["current"]["vym"]["cagr_pct"] == 10.61
      and v["current"]["spy"]["cagr_pct"] == 13.04
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 141
      and v["current"]["start"] == "2015-02-05"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"SMDV": 0.4, "VYM": 0.04})
check("SMDV/VYM: corr 0,845, betas 0,765/0,818, DD −24,7/−24,0, yield 2,50/2,35",
      v["current"]["corr_smdv_vym"] == 0.845
      and v["current"]["beta_smdv_spy"] == 0.765
      and v["current"]["beta_vym_spy"] == 0.818
      and v["current"]["smdv"]["max_dd_monthly_pct"] == -24.7
      and v["current"]["vym"]["max_dd_monthly_pct"] == -24.0
      and v["current"]["vym_own_start"] == "2006-11-16"
      and v["current"]["vym_own"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["smdv_dist_yield_pct"] == 2.5
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["smdv_dist_growth_pct"] == 13.4
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 9.17)

# rutas limpias: landings enlazan a anclas existentes
html = (ROOT / "docs" / "index.html").read_text()
for landing, anchors in (
        ("macro/index.html", ["pce-residencias-detalle",
                              "estructuras-educacion-manufactura",
                              "pce-medicos-detalle"]),
        ("estrategias/index.html", ["singapur-ews-asea", "smdv-vym",
                                    "regl-vym"])):
    txt = (ROOT / "docs" / landing).read_text()
    check(f"landing {landing}: anclas vivas + disclaimer",
          all(f'href="../#{a}"' in txt and f'id="{a}"' in html
              for a in anchors)
          and "no asesoramiento" in txt
          and 'href="../style.css"' in txt)

# notebooks ola 53
for nb_name in ("residencias_pce_y_estructuras_educacion_manufactura.ipynb",
                "singapur_ews_asea_y_smdv_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 53: todo OK")
sys.exit(1 if FAIL else 0)
