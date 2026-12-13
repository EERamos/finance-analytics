#!/usr/bin/env python3
"""Tests ola 50: seguro neto salud PCE, energía/manufactura,
EWC/FLCA, FVD/VYM.
Uso: .venv/bin/python tests/test_wave50.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_health_insurance_detail as phi
import structures_power_manufacturing as spm
import canada_ewc_flca as can
import dividend_fvd_vym as fvv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("médica sintético: 85,4/100 = 85,4% y buckets",
      phi.share_pct(85.4, 100) == 85.4
      and phi.bucket_of(74.99) == "Médica <75% seguro neto"
      and phi.bucket_of(75) == "75–82%"
      and phi.bucket_of(82) == "82–88%"
      and phi.bucket_of(88) == "Médica >88% seguro neto")
check("energía sintético: 53,84/100 = 53,84% y buckets",
      spm.share_pct(53.84, 100) == 53.84
      and spm.bucket_of(44.99) == "Energía <45% energía+manuf."
      and spm.bucket_of(45) == "45–55%"
      and spm.bucket_of(55) == "55–65%"
      and spm.bucket_of(65) == "Energía >65% energía+manuf.")
check("mezcla EWC sintética: 50/50 de +10% y 0% = +5% mensual",
      can.mix_stats(pd.DataFrame({"EWC": [10.0], "FLCA": [0.0]}),
                    50)["multiple"] == 1.05
      and can.beta_to(pd.Series([1.924, -3.848]),
                      pd.Series([2.0, -4.0])) == 0.962
      and can.FEES_PCT == {"EWC": 0.50, "FLCA": 0.09})
check("mezcla FVD sintética: 50/50 de +10% y 0% = +5% mensual",
      fvv.mix_stats(pd.DataFrame({"FVD": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and fvv.beta_to(pd.Series([1.52, -3.04]),
                      pd.Series([2.0, -4.0])) == 0.76
      and fvv.FEES_PCT == {"FVD": 0.62, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcehins_summary.json")
check("médica 85,4% seguro neto p98,5, compensación 12,89%, pérdida 1,71%",
      s["current"]["medical_total_pct"] == 85.4
      and s["current"]["workers_total_pct"] == 12.89
      and s["current"]["income_total_pct"] == 1.71
      and s["current"]["medical_percentile"] == 98.5
      and s["current"]["total_health_pct"] == 7.95
      and s["current"]["total_pce_pct"] == 1.36
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "82–88%")
check("seguro neto: identidad residuo 0,0, médica +6,01% i.a.",
      s["current"]["total_bn"] == 283.8
      and s["current"]["medical_bn"] == 242.4
      and s["current"]["workers_bn"] == 36.6
      and s["current"]["resid_bn"] == 0.0
      and s["current"]["ratio_medical_workers"] == 6.624
      and s["current"]["medical_yoy_pct"] == 6.01
      and s["current"]["workers_yoy_pct"] == -1.23
      and s["current"]["corr_forward_spy"] == 0.013
      and s["current"]["medical_max_year"] == 2021
      and s["current"]["workers_max_year"] == 1987
      and sum(b["years"] for b in s["buckets"]) == 66)

p = load("structpowermanuf_summary.json")
check("energía 53,84% del par, manufactura 46,16%, ratio 1,166",
      p["current"]["power_powermanuf_pct"] == 53.84
      and p["current"]["manuf_powermanuf_pct"] == 46.16
      and p["current"]["ratio_power_manuf"] == 1.166
      and p["current"]["power_percentile"] == 29.8
      and p["current"]["pair_total_pct"] == 37.16
      and p["current"]["power_struct_pct"] == 20.01
      and p["current"]["asof"] == "2026-09-30"
      and p["current"]["bucket_now"] == "45–55%")
check("manufactura −19,88% i.a., energía +8,94%, máximo 2010 mínimo 2024",
      p["current"]["manuf_yoy_pct"] == -19.88
      and p["current"]["power_yoy_pct"] == 8.94
      and p["current"]["struct_yoy_pct"] == 2.48
      and p["current"]["corr_forward_spy"] == -0.265
      and p["current"]["power_max_date"] == "2010-12-31"
      and p["current"]["power_min_date"] == "2024-09-30"
      and p["current"]["parts_sum_bn"] == p["current"]["struct_bn"]
      and sum(b["quarters"] for b in p["buckets"]) == 271)

c = load("canada_summary.json")
check("EWC 2,405x CAGR 10,24% vs FLCA 10,96% vs SPY 13,7%, sin GFC",
      c["current"]["ewc"]["multiple"] == 2.405
      and c["current"]["ewc"]["cagr_pct"] == 10.24
      and c["current"]["flca"]["cagr_pct"] == 10.96
      and c["current"]["spy"]["cagr_pct"] == 13.7
      and c["current"]["bbca"]["cagr_pct"] == 11.47
      and c["current"]["bbca_start"] == "2018-08-09"
      and c["current"]["months"] == 108
      and c["current"]["start"] == "2017-11-06"
      and c["current"]["asof"] == "2026-11-30")
check("Canadá: corr 0,993, betas SPY 0,962/0,935, yield 1,32/1,81, pivote FLCN",
      c["current"]["corr_ewc_flca"] == 0.993
      and c["current"]["beta_ewc_spy"] == 0.962
      and c["current"]["beta_flca_spy"] == 0.935
      and c["current"]["ewc"]["max_dd_monthly_pct"] == -26.9
      and c["current"]["flca"]["max_dd_monthly_pct"] == -25.7
      and c["current"]["ewc_own_start"] == "1996-03-18"
      and c["current"]["ewc_own"]["max_dd_monthly_pct"] == -56.6
      and c["current"]["ewc_dist_yield_pct"] == 1.32
      and c["current"]["flca_dist_yield_pct"] == 1.81
      and c["current"]["fees_pct"] == {"EWC": 0.5, "FLCA": 0.09}
      and "FLCN no es el ETF de Canadá" in c["meta"]["note"]
      and c["scenario_grid"][3]["cagr_pct"] == 10.61)

v = load("fvdvym_summary.json")
check("FVD 5,133x CAGR 8,52% vs VYM 9,19% vs SPY 10,61%, con GFC",
      v["current"]["fvd"]["multiple"] == 5.133
      and v["current"]["fvd"]["cagr_pct"] == 8.52
      and v["current"]["vym"]["cagr_pct"] == 9.19
      and v["current"]["spy"]["cagr_pct"] == 10.61
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 240
      and v["current"]["start"] == "2006-11-16"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"FVD": 0.62, "VYM": 0.04})
check("FVD/VYM: corr 0,952, betas 0,760/0,867, DD −45,4/−51,8, yield 2,27/2,35",
      v["current"]["corr_fvd_vym"] == 0.952
      and v["current"]["beta_fvd_spy"] == 0.76
      and v["current"]["beta_vym_spy"] == 0.867
      and v["current"]["fvd"]["max_dd_monthly_pct"] == -45.4
      and v["current"]["vym"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["fvd_own_start"] == "2003-08-27"
      and v["current"]["fvd_dist_yield_pct"] == 2.27
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["fvd_dist_growth_pct"] == 10.44
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 8.88)

# rutas limpias: landings enlazan a anclas existentes
html = (ROOT / "docs" / "index.html").read_text()
for landing, anchors in (
        ("macro/index.html", ["pce-seguro-salud-detalle",
                              "estructuras-energia-manufactura",
                              "pce-educacion-detalle"]),
        ("estrategias/index.html", ["canada-ewc-flca", "fvd-vym",
                                    "pey-vym"])):
    txt = (ROOT / "docs" / landing).read_text()
    check(f"landing {landing}: anclas vivas + disclaimer",
          all(f'href="../#{a}"' in txt and f'id="{a}"' in html
              for a in anchors)
          and "no asesoramiento" in txt
          and 'href="../style.css"' in txt)

# notebooks ola 50
for nb_name in ("seguro_salud_pce_y_estructuras_energia_manufactura.ipynb",
                "canada_ewc_flca_y_fvd_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 50: todo OK")
sys.exit(1 if FAIL else 0)
