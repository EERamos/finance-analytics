#!/usr/bin/env python3
"""Tests ola 46: PCE social/religioso, estructuras
oficina/salud, Japón EWJ/DXJ, HDV/VYM.
Uso: .venv/bin/python tests/test_wave46.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_social_religious_detail as psr
import structures_office_health as soh
import japan_ewj_dxj as jap
import high_dividend_hdv_vym as hvv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("social/relig. sintético: 352,602/1734,046 = 20,33% y buckets",
      psr.share_pct(352.602, 1734.046) == 20.33
      and psr.bucket_of(14.99) == "Social/relig. <15% otros serv."
      and psr.bucket_of(15) == "15–20%"
      and psr.bucket_of(20) == "20–25%"
      and psr.bucket_of(25) == "Social/relig. >25% otros serv.")
check("salud sintético: 35,76/100 = 35,76% y buckets",
      soh.share_pct(35.76, 100) == 35.76
      and soh.bucket_of(34.99) == "Salud <35% of.+salud"
      and soh.bucket_of(35) == "35–45%"
      and soh.bucket_of(45) == "45–55%"
      and soh.bucket_of(55) == "Salud >55% of.+salud")
check("mezcla EWJ sintética: 50/50 de +10% y 0% = +5% mensual",
      jap.mix_stats(pd.DataFrame({"EWJ": [10.0], "DXJ": [0.0]}),
                    50)["multiple"] == 1.05
      and jap.beta_to(pd.Series([1.462, -2.924]),
                      pd.Series([2.0, -4.0])) == 0.731
      and jap.FEES_PCT == {"EWJ": 0.49, "DXJ": 0.48})
check("mezcla HDV sintética: 50/50 de +10% y 0% = +5% mensual",
      hvv.mix_stats(pd.DataFrame({"HDV": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and hvv.beta_to(pd.Series([1.342, -2.684]),
                      pd.Series([2.0, -4.0])) == 0.671
      and hvv.FEES_PCT == {"HDV": 0.08, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcesocrel_summary.json")
check("social/relig. 20,33% otros serv. máximo, 1,69% PCE",
      s["current"]["soc_other_pct"] == 20.33
      and s["current"]["soc_pce_pct"] == 1.69
      and s["current"]["soc_serv_pct"] == 2.45
      and s["current"]["soc_percentile"] == 100.0
      and s["current"]["soc_max_year"] == 2025
      and s["current"]["soc_min_year"] == 1929
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "20–25%")
check("NPISH religioso final 46,24% del par, ingresos/bruta 7,57 vs 48,38",
      s["current"]["rel_final_bn"] == 111.3
      and s["current"]["ss_final_bn"] == 129.4
      and s["current"]["rel_pair_pct"] == 46.24
      and s["current"]["ss_pair_pct"] == 53.76
      and s["current"]["rel_rec_gross_pct"] == 7.57
      and s["current"]["ss_rec_gross_pct"] == 48.38
      and s["current"]["corr_forward_spy"] == 0.183
      and s["buckets"][3]["years"] == 0
      and sum(b["years"] for b in s["buckets"]) == 96)

p = load("structofficehealth_summary.json")
check("salud 35,76% del par, oficina 64,24%, ratio 0,557",
      p["current"]["health_pair_pct"] == 35.76
      and p["current"]["office_pair_pct"] == 64.24
      and p["current"]["ratio_health_office"] == 0.557
      and p["current"]["health_percentile"] == 56.7
      and p["current"]["pair_total_pct"] == 19.5
      and p["current"]["office_total_pct"] == 12.53
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "35–45%")
check("oficina +13,76% i.a., salud +6,89%, mismo padre W001",
      p["current"]["office_yoy_pct"] == 13.76
      and p["current"]["health_yoy_pct"] == 6.89
      and p["current"]["office_commhealth_pct"] == 40.38
      and p["current"]["health_commhealth_pct"] == 22.48
      and p["current"]["corr_forward_spy"] == 0.142
      and p["current"]["health_max_year"] == 1944
      and p["current"]["health_min_year"] == 1935
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("japan_summary.json")
check("EWJ 2,324x CAGR 4,22% vs DXJ 9,01% vs SPY 10,94%, con GFC",
      c["current"]["ewj"]["multiple"] == 2.324
      and c["current"]["ewj"]["cagr_pct"] == 4.22
      and c["current"]["dxj"]["cagr_pct"] == 9.01
      and c["current"]["spy"]["cagr_pct"] == 10.94
      and c["current"]["efa"]["cagr_pct"] == 5.18
      and c["current"]["months"] == 245
      and c["current"]["start"] == "2006-06-16"
      and c["current"]["asof"] == "2026-11-30")
check("Japón: corr 0,83, betas SPY 0,731/0,700, yield 4,08/0,95",
      c["current"]["corr_ewj_dxj"] == 0.83
      and c["current"]["beta_ewj_spy"] == 0.731
      and c["current"]["beta_dxj_spy"] == 0.7
      and c["current"]["ewj"]["max_dd_monthly_pct"] == -48.9
      and c["current"]["dxj"]["max_dd_monthly_pct"] == -45.6
      and c["current"]["ewj_own_start"] == "1996-03-18"
      and c["current"]["ewj_dist_yield_pct"] == 4.08
      and c["current"]["dxj_dist_yield_pct"] == 0.95
      and c["current"]["fees_pct"] == {"EWJ": 0.49, "DXJ": 0.48}
      and c["scenario_grid"][3]["cagr_pct"] == 6.71)

v = load("hdvvym_summary.json")
check("HDV 5,186x CAGR 11,08% vs VYM 11,87% vs SPY 13,48%, sin GFC",
      v["current"]["hdv"]["multiple"] == 5.186
      and v["current"]["hdv"]["cagr_pct"] == 11.08
      and v["current"]["vym"]["cagr_pct"] == 11.87
      and v["current"]["spy"]["cagr_pct"] == 13.48
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 188
      and v["current"]["start"] == "2011-03-31"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"HDV": 0.08, "VYM": 0.04})
check("HDV/VYM: corr 0,919, betas 0,671/0,815, DD −26,0/−24,0, yield 3,46/2,35",
      v["current"]["corr_hdv_vym"] == 0.919
      and v["current"]["beta_hdv_spy"] == 0.671
      and v["current"]["beta_vym_spy"] == 0.815
      and v["current"]["hdv"]["max_dd_monthly_pct"] == -26.0
      and v["current"]["vym"]["max_dd_monthly_pct"] == -24.0
      and v["current"]["vym_own"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["hdv_dist_yield_pct"] == 3.46
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["hdv_dist_growth_pct"] == 4.2
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 11.51)

# notebooks ola 46
for nb_name in ("social_religioso_pce_y_estructuras_oficina_salud.ipynb",
                "japon_ewj_dxj_y_hdv_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 46: todo OK")
sys.exit(1 if FAIL else 0)
