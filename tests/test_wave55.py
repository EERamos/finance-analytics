#!/usr/bin/env python3
"""Tests ola 55: electricidad PCE precio/volumen,
educación/energía, EIDO/ASEA, DHS/VYM.
Uso: .venv/bin/python tests/test_wave55.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_electricity_price_volume as ele
import structures_education_power as sep
import indonesia_eido_asea as ido
import dividend_dhs_vym as dhs

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("electricidad sintético: cuota, buckets y descomposición log",
      ele.share_pct(55.35, 100) == 55.35
      and ele.bucket_of(-0.01) == "Precio electricidad <0% i.a."
      and ele.bucket_of(0) == "0–3%"
      and ele.bucket_of(3) == "3–6%"
      and ele.bucket_of(6) == "Precio electricidad >6% i.a."
      and ele.decomp(pd.Series({2019: 100.0, 2025: 144.1}),
                     pd.Series({2019: 100.0, 2025: 137.0}),
                     pd.Series({2019: 100.0, 2025: 105.2}),
                     2019, 2025)["price_share_log_pct"] == 86.2)
check("educación/energía sintético: 84,76/100 y buckets",
      sep.share_pct(84.76, 100) == 84.76
      and sep.bucket_of(69.99) == "Energía <70% educación+energía"
      and sep.bucket_of(70) == "70–82%"
      and sep.bucket_of(82) == "82–90%"
      and sep.bucket_of(90) == "Energía >90% educación+energía")
check("mezcla EIDO sintética: 50/50 de +10% y 0% = +5% mensual",
      ido.mix_stats(pd.DataFrame({"EIDO": [10.0], "ASEA": [0.0]}),
                    50)["multiple"] == 1.05
      and ido.beta_to(pd.Series([1.558, -3.116]),
                      pd.Series([2.0, -4.0])) == 0.779
      and ido.FEES_PCT == {"EIDO": 0.59, "ASEA": 0.65})
check("mezcla DHS sintética: 50/50 de +10% y 0% = +5% mensual",
      dhs.mix_stats(pd.DataFrame({"DHS": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and dhs.beta_to(pd.Series([1.694, -3.388]),
                      pd.Series([2.0, -4.0])) == 0.847
      and dhs.FEES_PCT == {"DHS": 0.38, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pceelec_summary.json")
check("electricidad 269,9 miles M, 1,29% PCE, nominal +7,00% = precio +4,71% + volumen +2,19%",
      s["current"]["elec_bn"] == 269.9
      and s["current"]["elec_pce_pct"] == 1.29
      and s["current"]["elec_util_pct"] == 55.35
      and s["current"]["elec_yoy_pct"] == 7.0
      and s["current"]["price_yoy_pct"] == 4.71
      and s["current"]["qty_yoy_pct"] == 2.19
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "3–6%")
check("desde 2019 ×1,441 precio 86,1% volumen 13,9%; dental precio 64,9%",
      s["current"]["since"]["2019"]["nominal_multiple"] == 1.441
      and s["current"]["since"]["2019"]["price_share_log_pct"] == 86.1
      and s["current"]["since"]["2019"]["qty_share_log_pct"] == 13.9
      and s["current"]["since"]["2000"]["price_share_log_pct"] == 81.4
      and s["current"]["dent_since"]["2019"]["price_share_log_pct"] == 64.9
      and s["current"]["phys_since"]["2019"]["price_share_log_pct"] == 27.0
      and s["current"]["corr_forward_spy"] == -0.007
      and s["current"]["price_max_year"] == 1974
      and s["current"]["qty_min_year"] == 2023
      and sum(b["years"] for b in s["buckets"]) == 95
      and "CCXXXI" in s["meta"]["note"])

p = load("structeducpower_summary.json")
check("energía 84,76% del par, educación 15,24%, ratio 5,560, p48,5",
      p["current"]["power_pair_pct"] == 84.76
      and p["current"]["educ_pair_pct"] == 15.24
      and p["current"]["ratio_power_educ"] == 5.56
      and p["current"]["power_percentile"] == 48.5
      and p["current"]["pair_total_pct"] == 18.73
      and p["current"]["power_total_pct"] == 15.88
      and p["current"]["power_parent_pct"] == 84.9
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "82–90%")
check("energía +3,60% i.a., educación −0,99%, par nuevo declarado",
      p["current"]["power_yoy_pct"] == 3.6
      and p["current"]["educ_yoy_pct"] == -0.99
      and p["current"]["total_yoy_pct"] == -1.15
      and p["current"]["corr_forward_spy"] == 0.252
      and p["current"]["power_max_year"] == 1943
      and p["current"]["power_min_year"] == 1997
      and "educación/energía nuevo" in p["meta"]["note"]
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("indonesia_summary.json")
check("EIDO 0,544x CAGR −3,79% vs ASEA 4,60% vs SPY 13,40%, sin GFC",
      c["current"]["eido"]["multiple"] == 0.544
      and c["current"]["eido"]["cagr_pct"] == -3.79
      and c["current"]["asea"]["cagr_pct"] == 4.6
      and c["current"]["spy"]["cagr_pct"] == 13.4
      and c["current"]["months"] == 189
      and c["current"]["start"] == "2011-02-17"
      and c["current"]["asof"] == "2026-11-30")
check("Indonesia: corr 0,762, betas SPY 0,779/0,750, yield 3,93/4,24, ASEA en CCXXXIII",
      c["current"]["corr_eido_asea"] == 0.762
      and c["current"]["beta_eido_spy"] == 0.779
      and c["current"]["beta_asea_spy"] == 0.75
      and c["current"]["eido"]["max_dd_monthly_pct"] == -62.3
      and c["current"]["asea"]["max_dd_monthly_pct"] == -35.0
      and c["current"]["eido_own_start"] == "2010-05-07"
      and c["current"]["eido_own"]["cagr_pct"] == -2.34
      and c["current"]["eido_dist_yield_pct"] == 3.93
      and c["current"]["asea_dist_yield_pct"] == 4.24
      and c["current"]["fees_pct"] == {"EIDO": 0.59, "ASEA": 0.65}
      and "CCXXXIII" in c["meta"]["note"]
      and c["scenario_grid"][3]["cagr_pct"] == 0.62)

v = load("dhsvym_summary.json")
check("DHS 4,384x CAGR 7,67% vs VYM 9,19% vs SPY 10,61%, con GFC",
      v["current"]["dhs"]["multiple"] == 4.384
      and v["current"]["dhs"]["cagr_pct"] == 7.67
      and v["current"]["vym"]["cagr_pct"] == 9.19
      and v["current"]["spy"]["cagr_pct"] == 10.61
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 240
      and v["current"]["start"] == "2006-11-16"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"DHS": 0.38, "VYM": 0.04})
check("DHS/VYM: corr 0,948, betas 0,847/0,867, DD −63,1/−51,8, yield 3,48/2,35",
      v["current"]["corr_dhs_vym"] == 0.948
      and v["current"]["beta_dhs_spy"] == 0.847
      and v["current"]["beta_vym_spy"] == 0.867
      and v["current"]["dhs"]["max_dd_monthly_pct"] == -63.1
      and v["current"]["vym"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["dhs_own_start"] == "2006-06-16"
      and v["current"]["dhs_own"]["cagr_pct"] == 8.1
      and v["current"]["dhs_dist_yield_pct"] == 3.48
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["dhs_dist_growth_pct"] == 4.96
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and "con GFC" in v["meta"]["note"]
      and v["scenario_grid"][3]["cagr_pct"] == 8.46)

# rutas limpias: landings enlazan a anclas existentes
html = (ROOT / "docs" / "index.html").read_text()
for landing, anchors in (
        ("macro/index.html", ["pce-electricidad-detalle",
                              "estructuras-educacion-energia",
                              "pce-dental-detalle"]),
        ("estrategias/index.html", ["indonesia-eido-asea", "dhs-vym",
                                    "tailandia-thd-asea"])):
    txt = (ROOT / "docs" / landing).read_text()
    check(f"landing {landing}: anclas vivas + disclaimer",
          all(f'href="../#{a}"' in txt and f'id="{a}"' in html
              for a in anchors)
          and "no asesoramiento" in txt
          and 'href="../style.css"' in txt)

# notebooks ola 55
for nb_name in ("electricidad_pce_y_estructuras_educacion_energia.ipynb",
                "indonesia_eido_asea_y_dhs_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 55: todo OK")
sys.exit(1 if FAIL else 0)
