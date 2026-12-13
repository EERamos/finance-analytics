#!/usr/bin/env python3
"""Tests ola 48: comunicación PCE, manufactura/comercial,
EWU/FLGB, DIV/VYM.
Uso: .venv/bin/python tests/test_wave48.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_communication_detail as pcd
import structures_manufacturing_commercial as smc
import uk_ewu_flgb as ukf
import high_dividend_div_vym as dvv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("internet sintético: 36,45/100 = 36,45% y buckets",
      pcd.share_pct(36.45, 100) == 36.45
      and pcd.bucket_of(9.99) == "Internet <10% comunicación"
      and pcd.bucket_of(10) == "10–25%"
      and pcd.bucket_of(25) == "25–35%"
      and pcd.bucket_of(35) == "Internet >35% comunicación")
check("comercial sintético: 58,15/100 = 58,15% y buckets",
      smc.share_pct(58.15, 100) == 58.15
      and smc.bucket_of(44.99) == "Comercial <45% manuf.+comercial"
      and smc.bucket_of(45) == "45–55%"
      and smc.bucket_of(55) == "55–65%"
      and smc.bucket_of(65) == "Comercial >65% manuf.+comercial")
check("mezcla EWU sintética: 50/50 de +10% y 0% = +5% mensual",
      ukf.mix_stats(pd.DataFrame({"EWU": [10.0], "FLGB": [0.0]}),
                    50)["multiple"] == 1.05
      and ukf.beta_to(pd.Series([1.482, -2.964]),
                      pd.Series([2.0, -4.0])) == 0.741
      and ukf.FEES_PCT == {"EWU": 0.50, "FLGB": 0.09})
check("mezcla DIV sintética: 50/50 de +10% y 0% = +5% mensual",
      dvv.mix_stats(pd.DataFrame({"DIV": [10.0], "VYM": [0.0]}),
                    50)["multiple"] == 1.05
      and dvv.beta_to(pd.Series([1.656, -3.312]),
                      pd.Series([2.0, -4.0])) == 0.828
      and dvv.FEES_PCT == {"DIV": 0.45, "VYM": 0.04})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcecomm_summary.json")
check("internet 36,45% comunicación p100, telecom 58,62%, postal 4,94%",
      s["current"]["internet_comm_pct"] == 36.45
      and s["current"]["telecom_comm_pct"] == 58.62
      and s["current"]["postal_comm_pct"] == 4.94
      and s["current"]["internet_percentile"] == 100.0
      and s["current"]["comm_other_pct"] == 18.45
      and s["current"]["comm_pce_pct"] == 1.53
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "Internet >35% comunicación")
check("comunicación: identidad sin residuo, postal −8,48% i.a.",
      s["current"]["comm_bn"] == 319.9
      and s["current"]["telecom_bn"] == 187.5
      and s["current"]["internet_bn"] == 116.6
      and s["current"]["resid_bn"] == 0.0
      and s["current"]["ratio_telecom_internet"] == 1.608
      and s["current"]["postal_yoy_pct"] == -8.48
      and s["current"]["internet_yoy_pct"] == 5.46
      and s["current"]["corr_forward_spy"] == 0.069
      and s["buckets"][3]["years"] == 1
      and sum(b["years"] for b in s["buckets"]) == 96)

p = load("structmanufcomm_summary.json")
check("comercial 58,15% del par, manufactura 41,85%, ratio 1,389",
      p["current"]["comm_pair_pct"] == 58.15
      and p["current"]["manuf_pair_pct"] == 41.85
      and p["current"]["ratio_comm_manuf"] == 1.389
      and p["current"]["comm_percentile"] == 26.8
      and p["current"]["pair_total_pct"] == 53.35
      and p["current"]["comm_total_pct"] == 31.02
      and p["current"]["asof"] == "2025"
      and p["current"]["bucket_now"] == "55–65%")
check("manufactura −12,14% i.a., comercial +3,46%, máximo 2004 mínimo 1943",
      p["current"]["manuf_yoy_pct"] == -12.14
      and p["current"]["comm_yoy_pct"] == 3.46
      and p["current"]["total_yoy_pct"] == -1.15
      and p["current"]["corr_forward_spy"] == -0.279
      and p["current"]["comm_max_year"] == 2004
      and p["current"]["comm_min_year"] == 1943
      and sum(b["years"] for b in p["buckets"]) == 96)

c = load("uk_summary.json")
check("EWU 1,88x CAGR 7,27% vs FLGB 7,79% vs SPY 13,7%, sin GFC",
      c["current"]["ewu"]["multiple"] == 1.88
      and c["current"]["ewu"]["cagr_pct"] == 7.27
      and c["current"]["flgb"]["cagr_pct"] == 7.79
      and c["current"]["spy"]["cagr_pct"] == 13.7
      and c["current"]["ewus"]["cagr_pct"] == 3.03
      and c["current"]["months"] == 108
      and c["current"]["start"] == "2017-11-06"
      and c["current"]["asof"] == "2026-11-30")
check("Reino Unido: corr 0,993, betas SPY 0,741/0,787, yield 3,23/2,96",
      c["current"]["corr_ewu_flgb"] == 0.993
      and c["current"]["beta_ewu_spy"] == 0.741
      and c["current"]["beta_flgb_spy"] == 0.787
      and c["current"]["ewu"]["max_dd_monthly_pct"] == -30.0
      and c["current"]["flgb"]["max_dd_monthly_pct"] == -30.1
      and c["current"]["ewu_own_start"] == "1996-03-18"
      and c["current"]["ewu_own"]["max_dd_monthly_pct"] == -59.9
      and c["current"]["ewu_dist_yield_pct"] == 3.23
      and c["current"]["flgb_dist_yield_pct"] == 2.96
      and c["current"]["fees_pct"] == {"EWU": 0.5, "FLGB": 0.09}
      and "HEWU" in c["meta"]["note"]
      and c["scenario_grid"][3]["cagr_pct"] == 7.54)

v = load("divvym_summary.json")
check("DIV 1,788x CAGR 4,34% vs VYM 11,46% vs SPY 13,84%, sin GFC",
      v["current"]["div"]["multiple"] == 1.788
      and v["current"]["div"]["cagr_pct"] == 4.34
      and v["current"]["vym"]["cagr_pct"] == 11.46
      and v["current"]["spy"]["cagr_pct"] == 13.84
      and v["current"]["schd"]["cagr_pct"] == 13.44
      and v["current"]["schd_start"] == "2011-10-20"
      and v["current"]["months"] == 164
      and v["current"]["start"] == "2013-03-12"
      and v["current"]["asof"] == "2026-11-30"
      and v["current"]["fees_pct"] == {"DIV": 0.45, "VYM": 0.04})
check("DIV/VYM: corr 0,838, betas 0,828/0,825, DD −44,9/−24,0, yield 7,01/2,35",
      v["current"]["corr_div_vym"] == 0.838
      and v["current"]["beta_div_spy"] == 0.828
      and v["current"]["beta_vym_spy"] == 0.825
      and v["current"]["div"]["max_dd_monthly_pct"] == -44.9
      and v["current"]["vym"]["max_dd_monthly_pct"] == -24.0
      and v["current"]["vym_own"]["max_dd_monthly_pct"] == -51.8
      and v["current"]["div_dist_yield_pct"] == 7.01
      and v["current"]["vym_dist_yield_pct"] == 2.35
      and v["current"]["div_dist_growth_pct"] == -0.25
      and v["current"]["vym_dist_growth_pct"] == 5.27
      and v["scenario_grid"][3]["cagr_pct"] == 8.0)

# rutas limpias: landings enlazan a anclas existentes
html = (ROOT / "docs" / "index.html").read_text()
for landing, anchors in (
        ("macro/index.html", ["pce-comunicacion-detalle",
                              "estructuras-manufactura-comercial"]),
        ("estrategias/index.html", ["reino-unido-ewu-flgb", "div-vym"])):
    txt = (ROOT / "docs" / landing).read_text()
    check(f"landing {landing}: anclas vivas + disclaimer",
          all(f'href="../#{a}"' in txt and f'id="{a}"' in html
              for a in anchors)
          and "no asesoramiento" in txt
          and 'href="../style.css"' in txt)

# notebooks ola 48
for nb_name in ("comunicacion_pce_y_estructuras_manufactura_comercial.ipynb",
                "reino_unido_ewu_flgb_y_div_vym.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 48: todo OK")
sys.exit(1 if FAIL else 0)
