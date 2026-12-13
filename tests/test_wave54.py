#!/usr/bin/env python3
"""Tests ola 54: dental PCE precio/volumen,
educación/comercial, THD/ASEA, SDOG/VYM.
Uso: .venv/bin/python tests/test_wave54.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_dental_price_volume as den
import structures_education_commercial as sec
import thailand_thd_asea as tha
import dividend_sdog_vym as sdo

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("dental sintético: cuota, buckets y descomposición log",
      den.share_pct(27.0, 100) == 27.0
      and den.bucket_of(1.99) == "Precio dental <2% i.a."
      and den.bucket_of(2) == "2–4%"
      and den.bucket_of(4) == "4–6%"
      and den.bucket_of(6) == "Precio dental >6% i.a."
      and den.decomp(pd.Series({2019: 100.0, 2025: 140.6}),
                     pd.Series({2019: 100.0, 2025: 109.6}),
                     pd.Series({2019: 100.0, 2025: 128.2}),
                     2019, 2025)["price_share_log_pct"] == 26.9)
check("educación sintético: 91,57/100 = 91,57% y buckets",
      sec.share_pct(91.57, 100) == 91.57
      and sec.bucket_of(84.99) == "Comercial <85% educación+comercial"
      and sec.bucket_of(85) == "85–90%"
      and sec.bucket_of(90) == "90–95%"
      and sec.bucket_of(95) == "Comercial >95% educación+comercial")
check("mezcla THD sintética: 50/50 de +10% y 0% = +5% mensual",
      tha.mix_stats(pd.DataFrame({"THD": [10.0], "ASEA": [0.0]}),
                    50)["multiple"] == 1.05
      and tha.beta_to(pd.Series([1.578, -3.156]),
                      pd.Series([2.0, -4.0])) == 0.789
      and tha.FEES_PCT == {"THD": 0.59, "ASEA": 0.65})
check("mezcla SDOG sintética: 50/50 de +10% y 0% = +5% mensual",
      sdo.mix_stats(pd.DataFrame({"SDOG": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and sdo.beta_to(pd.Series([1.808, -3.616]),
                      pd.Series([2.0, -4.0])) == 0.904
      and sdo.FEES_PCT == {"SDOG": 0.36, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcedental_summary.json")
check("dental 198,2 miles M, 0,95% PCE, nominal +6,74% = precio +2,83% + volumen +3,80%",
      s["current"]["dent_bn"] == 198.2
      and s["current"]["dent_pce_pct"] == 0.95
      and s["current"]["dent_health_pct"] == 5.55
      and s["current"]["dent_yoy_pct"] == 6.74
      and s["current"]["price_yoy_pct"] == 2.83
      and s["current"]["qty_yoy_pct"] == 3.8
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "2–4%")
check("desde 2019 ×1,395 precio 64,9% volumen 35,1%; médicos precio 27,0%",
      s["current"]["since"]["2019"]["nominal_multiple"] == 1.395
      and s["current"]["since"]["2019"]["price_share_log_pct"] == 64.9
      and s["current"]["since"]["2019"]["qty_share_log_pct"] == 35.1
      and s["current"]["since"]["2000"]["price_share_log_pct"] == 76.3
      and s["current"]["hosp_since"]["2019"]["price_share_log_pct"] == 52.3
      and s["current"]["phys_since"]["2019"]["price_share_log_pct"] == 27.0
      and s["current"]["corr_forward_spy"] == -0.187
      and s["current"]["price_max_year"] == 1980
      and s["current"]["qty_min_year"] == 2020
      and sum(b["years"] for b in s["buckets"]) == 95
      and "CCXXVII" in s["meta"]["note"])

p = load("structeduccomm_summary.json")
check("comercial 91,57% del par, educación 8,43%, ratio 10,861, p63,9",
      p["current"]["comm_pair_pct"] == 91.57
      and p["current"]["educ_pair_pct"] == 8.43
      and p["current"]["ratio_comm_educ"] == 10.861
      and p["current"]["comm_percentile"] == 63.9
      and p["current"]["pair_total_pct"] == 33.88
      and p["current"]["comm_total_pct"] == 31.02
      and p["current"]["educ_other_pct"] == 15.83
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "90–95%")
check("comercial +3,46% i.a., educación −0,99%, par nuevo declarado",
      p["current"]["comm_yoy_pct"] == 3.46
      and p["current"]["educ_yoy_pct"] == -0.99
      and p["current"]["total_yoy_pct"] == -1.15
      and p["current"]["corr_forward_spy"] == 0.002
      and p["current"]["comm_max_year"] == 1985
      and p["current"]["comm_min_year"] == 1952
      and "educación/comercial nuevo" in p["meta"]["note"]
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("thailand_summary.json")
check("THD 1,652x CAGR 3,24% vs ASEA 4,60% vs SPY 13,40%, sin GFC",
      c["current"]["thd"]["multiple"] == 1.652
      and c["current"]["thd"]["cagr_pct"] == 3.24
      and c["current"]["asea"]["cagr_pct"] == 4.6
      and c["current"]["spy"]["cagr_pct"] == 13.4
      and c["current"]["months"] == 189
      and c["current"]["start"] == "2011-02-17"
      and c["current"]["asof"] == "2026-11-30")
check("Tailandia: corr 0,819, betas SPY 0,789/0,750, yield 3,89/4,24, ASEA en CCXXIX",
      c["current"]["corr_thd_asea"] == 0.819
      and c["current"]["beta_thd_spy"] == 0.789
      and c["current"]["beta_asea_spy"] == 0.75
      and c["current"]["thd"]["max_dd_monthly_pct"] == -40.0
      and c["current"]["asea"]["max_dd_monthly_pct"] == -35.0
      and c["current"]["thd_own_start"] == "2008-04-01"
      and c["current"]["thd_own"]["max_dd_monthly_pct"] == -58.4
      and c["current"]["thd_dist_yield_pct"] == 3.89
      and c["current"]["asea_dist_yield_pct"] == 4.24
      and c["current"]["fees_pct"] == {"THD": 0.59, "ASEA": 0.65}
      and "CCXXIX" in c["meta"]["note"]
      and c["scenario_grid"][3]["cagr_pct"] == 4.1)

v = load("sdogvym_summary.json")
check("SDOG 4,776x CAGR 11,53% vs VYM 11,94% vs SPY 14,31%, sin GFC",
      v["current"]["sdog"]["multiple"] == 4.776
      and v["current"]["sdog"]["cagr_pct"] == 11.53
      and v["current"]["vym"]["cagr_pct"] == 11.94
      and v["current"]["spy"]["cagr_pct"] == 14.31
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 172
      and v["current"]["start"] == "2012-07-16"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"SDOG": 0.36, "VYM": 0.04})
check("SDOG/VYM: corr 0,944, betas 0,904/0,827, DD −32,1/−24,0, yield 3,53/2,35",
      v["current"]["corr_sdog_vym"] == 0.944
      and v["current"]["beta_sdog_spy"] == 0.904
      and v["current"]["beta_vym_spy"] == 0.827
      and v["current"]["sdog"]["max_dd_monthly_pct"] == -32.1
      and v["current"]["vym"]["max_dd_monthly_pct"] == -24.0
      and v["current"]["vym_own_start"] == "2006-11-16"
      and v["current"]["vym_own"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["sdog_dist_yield_pct"] == 3.53
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["sdog_dist_growth_pct"] == 5.31
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 11.77)

# rutas limpias: landings enlazan a anclas existentes
html = (ROOT / "docs" / "index.html").read_text()
for landing, anchors in (
        ("macro/index.html", ["pce-dental-detalle",
                              "estructuras-educacion-comercial",
                              "pce-residencias-detalle"]),
        ("estrategias/index.html", ["tailandia-thd-asea", "sdog-vym",
                                    "smdv-vym"])):
    txt = (ROOT / "docs" / landing).read_text()
    check(f"landing {landing}: anclas vivas + disclaimer",
          all(f'href="../#{a}"' in txt and f'id="{a}"' in html
              for a in anchors)
          and "no asesoramiento" in txt
          and 'href="../style.css"' in txt)

# notebooks ola 54
for nb_name in ("dental_pce_y_estructuras_educacion_comercial.ipynb",
                "tailandia_thd_asea_y_sdog_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 54: todo OK")
sys.exit(1 if FAIL else 0)
