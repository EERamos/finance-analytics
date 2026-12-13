#!/usr/bin/env python3
"""Tests ola 49: educación PCE, minería/manufactura,
EWA/FLAU, PEY/VYM.
Uso: .venv/bin/python tests/test_wave49.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_education_detail as ped
import structures_mining_manufacturing as smm
import australia_ewa_flau as aus
import high_dividend_pey_vym as pyv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("superior sintético: 57,58/100 = 57,58% y buckets",
      ped.share_pct(57.58, 100) == 57.58
      and ped.bucket_of(49.99) == "Superior <50% educación"
      and ped.bucket_of(50) == "50–57%"
      and ped.bucket_of(57) == "57–62%"
      and ped.bucket_of(62) == "Superior >62% educación")
check("minería sintético: 30,71/100 = 30,71% y buckets",
      smm.share_pct(30.71, 100) == 30.71
      and smm.bucket_of(34.99) == "Minería <35% minería+manuf."
      and smm.bucket_of(35) == "35–50%"
      and smm.bucket_of(50) == "50–65%"
      and smm.bucket_of(65) == "Minería >65% minería+manuf.")
check("mezcla EWA sintética: 50/50 de +10% y 0% = +5% mensual",
      aus.mix_stats(pd.DataFrame({"EWA": [10.0], "FLAU": [0.0]}),
                    50)["multiple"] == 1.05
      and aus.beta_to(pd.Series([1.946, -3.892]),
                      pd.Series([2.0, -4.0])) == 0.973
      and aus.FEES_PCT == {"EWA": 0.50, "FLAU": 0.09})
check("mezcla PEY sintética: 50/50 de +10% y 0% = +5% mensual",
      pyv.mix_stats(pd.DataFrame({"PEY": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and pyv.beta_to(pd.Series([1.746, -3.492]),
                      pd.Series([2.0, -4.0])) == 0.873
      and pyv.FEES_PCT == {"PEY": 0.68, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pceedu_summary.json")
check("superior 57,58% educación p55,7, vocacional 24,16%, guardería 18,26%",
      s["current"]["higher_edu_pct"] == 57.58
      and s["current"]["vocational_edu_pct"] == 24.16
      and s["current"]["nursery_edu_pct"] == 18.26
      and s["current"]["higher_percentile"] == 55.7
      and s["current"]["edu_other_pct"] == 20.98
      and s["current"]["edu_pce_pct"] == 1.74
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "57–62%")
check("educación: identidad residuo 0,001, guardería +6,53% i.a.",
      s["current"]["edu_bn"] == 363.8
      and s["current"]["higher_bn"] == 209.5
      and s["current"]["vocational_bn"] == 87.9
      and s["current"]["resid_bn"] == 0.001
      and s["current"]["ratio_higher_nursery"] == 3.152
      and s["current"]["nursery_yoy_pct"] == 6.53
      and s["current"]["higher_yoy_pct"] == 1.01
      and s["current"]["corr_forward_spy"] == -0.109
      and s["current"]["higher_max_year"] == 2012
      and sum(b["years"] for b in s["buckets"]) == 96)

p = load("structminingmanuf_summary.json")
check("minería 30,71% del par, manufactura 69,29%, ratio 2,256",
      p["current"]["mining_pair_pct"] == 30.71
      and p["current"]["manuf_pair_pct"] == 69.29
      and p["current"]["ratio_manuf_mining"] == 2.256
      and p["current"]["mining_percentile"] == 12.4
      and p["current"]["pair_total_pct"] == 32.23
      and p["current"]["mining_total_pct"] == 9.9
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "Minería <35% minería+manuf.")
check("manufactura −12,14% i.a., minería −2,27%, máximo 2012 mínimo 1966",
      p["current"]["manuf_yoy_pct"] == -12.14
      and p["current"]["mining_yoy_pct"] == -2.27
      and p["current"]["total_yoy_pct"] == -1.15
      and p["current"]["corr_forward_spy"] == -0.046
      and p["current"]["mining_max_year"] == 2012
      and p["current"]["mining_min_year"] == 1966
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("australia_summary.json")
check("EWA 1,766x CAGR 6,53% vs FLAU 7,05% vs SPY 13,7%, sin GFC",
      c["current"]["ewa"]["multiple"] == 1.766
      and c["current"]["ewa"]["cagr_pct"] == 6.53
      and c["current"]["flau"]["cagr_pct"] == 7.05
      and c["current"]["spy"]["cagr_pct"] == 13.7
      and c["current"]["flax"]["cagr_pct"] == 5.67
      and c["current"]["flax_start"] == "2018-02-08"
      and c["current"]["months"] == 108
      and c["current"]["start"] == "2017-11-06"
      and c["current"]["asof"] == "2026-11-30")
check("Australia: corr 0,994, betas SPY 0,973/1,013, yield 3,10/3,27, pivote FLAX",
      c["current"]["corr_ewa_flau"] == 0.994
      and c["current"]["beta_ewa_spy"] == 0.973
      and c["current"]["beta_flau_spy"] == 1.013
      and c["current"]["ewa"]["max_dd_monthly_pct"] == -31.4
      and c["current"]["flau"]["max_dd_monthly_pct"] == -31.7
      and c["current"]["ewa_own_start"] == "1996-03-18"
      and c["current"]["ewa_own"]["max_dd_monthly_pct"] == -63.8
      and c["current"]["ewa_dist_yield_pct"] == 3.1
      and c["current"]["flau_dist_yield_pct"] == 3.27
      and c["current"]["fees_pct"] == {"EWA": 0.5, "FLAU": 0.09}
      and "FLAX no es Australia" in c["meta"]["note"]
      and c["scenario_grid"][3]["cagr_pct"] == 6.79)

v = load("peyvym_summary.json")
check("PEY 3,513x CAGR 6,48% vs VYM 9,19% vs SPY 10,61%, con GFC",
      v["current"]["pey"]["multiple"] == 3.513
      and v["current"]["pey"]["cagr_pct"] == 6.48
      and v["current"]["vym"]["cagr_pct"] == 9.19
      and v["current"]["spy"]["cagr_pct"] == 10.61
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 240
      and v["current"]["start"] == "2006-11-16"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"PEY": 0.68, "VYM": 0.04})
check("PEY/VYM: corr 0,879, betas 0,873/0,867, DD −67,5/−51,8, yield 4,64/2,35",
      v["current"]["corr_pey_vym"] == 0.879
      and v["current"]["beta_pey_spy"] == 0.873
      and v["current"]["beta_vym_spy"] == 0.867
      and v["current"]["pey"]["max_dd_monthly_pct"] == -67.5
      and v["current"]["vym"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["pey_own_start"] == "2004-12-09"
      and v["current"]["pey_dist_yield_pct"] == 4.64
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["pey_dist_growth_pct"] == 7.19
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 7.94)

# rutas limpias: landings enlazan a anclas existentes
html = (ROOT / "docs" / "index.html").read_text()
for landing, anchors in (
        ("macro/index.html", ["pce-educacion-detalle",
                              "estructuras-mineria-manufactura",
                              "pce-comunicacion-detalle"]),
        ("estrategias/index.html", ["australia-ewa-flau", "pey-vym",
                                    "div-vym"])):
    txt = (ROOT / "docs" / landing).read_text()
    check(f"landing {landing}: anclas vivas + disclaimer",
          all(f'href="../#{a}"' in txt and f'id="{a}"' in html
              for a in anchors)
          and "no asesoramiento" in txt
          and 'href="../style.css"' in txt)

# notebooks ola 49
for nb_name in ("educacion_pce_y_estructuras_mineria_manufactura.ipynb",
                "australia_ewa_flau_y_pey_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 49: todo OK")
sys.exit(1 if FAIL else 0)
