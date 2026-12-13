#!/usr/bin/env python3
"""Tests ola 34: composición del PCE, inventarios contra inversión
fija, blockchain BLOK/BKCH, small cap IJR/VB.
Uso: .venv/bin/python tests/test_wave34.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_composition as pc
import inventory_fixed_investment as iv
import blockchain_blok_bkch as bc
import smallcap_ijr_vb as sc

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("PCE sintético: 15518,1/22562,2 = 68,78% y buckets",
      pc.share_pct(15518.1, 22562.2) == 68.78
      and pc.bucket_of(59.99) == "Servicios <60% PCE"
      and pc.bucket_of(60) == "60–65%"
      and pc.bucket_of(65) == "65–68%"
      and pc.bucket_of(68) == "Servicios >68% PCE")
check("equipo/IP sintético: 2,22−0,27 = 1,95 y buckets inventarios",
      iv.equip_ip_pp(2.22, 0.27) == 1.95
      and iv.bucket_of(-0.51) == "Inventarios <−0,5 pp"
      and iv.bucket_of(-0.5) == "−0,5–0 pp"
      and iv.bucket_of(0) == "0–0,5 pp"
      and iv.bucket_of(0.5) == "Inventarios >0,5 pp")
check("mezcla BLOK sintética: 50/50 de +10% y 0% = +5% mensual",
      bc.mix_stats(pd.DataFrame({"BLOK": [10.0], "BKCH": [0.0]}),
                   50)["multiple"] == 1.05
      and bc.beta_to(pd.Series([4.39, -8.78]),
                     pd.Series([2.0, -4.0])) == 2.195
      and bc.FEES_PCT == {"BLOK": 0.70, "BKCH": 0.50})
check("mezcla IJR sintética: 50/50 de +10% y 0% = +5% mensual",
      sc.mix_stats(pd.DataFrame({"IJR": [10.0], "VB": [0.0]}),
                   50)["multiple"] == 1.05
      and sc.beta_to(pd.Series([2.276, -4.552]),
                     pd.Series([2.0, -4.0])) == 1.138
      and sc.FEES_PCT == {"IJR": 0.06, "VB": 0.03})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcecomp_summary.json")
check("PCE servicios 68,78% p97,8, no duraderos 20,4% p2,5, duraderos 10,82%",
      s["current"]["serv_share_pct"] == 68.78
      and s["current"]["serv_percentile"] == 97.8
      and s["current"]["nondur_share_pct"] == 20.4
      and s["current"]["nondur_percentile"] == 2.5
      and s["current"]["dur_share_pct"] == 10.82
      and s["current"]["goods_share_pct"] == 31.22
      and s["current"]["asof"] == "2026-10-31"
      and s["current"]["bucket_now"] == "Servicios >68% PCE")
check("PCE no anuncia: forward SPY 0,122, bucket <60% sin SPY, 802m",
      s["current"]["corr_forward_spy"] == 0.122
      and s["current"]["serv_max_pct"] == 69.33
      and s["buckets"][0]["spy_months"] == 0
      and s["buckets"][0]["spy_fwd12_median_pct"] is None
      and s["buckets"][3]["spy_fwd12_median_pct"] == 16.81
      and sum(b["months"] for b in s["buckets"]) == 802
      and s["scenario_grid"][-1]["bucket"] == "Servicios >68% PCE")

p = load("invfixed_summary.json")
check("I fija 2,1 + inventarios 1,64 p80,5 = 3,74 pp, PIB 4,3% SAAR",
      p["current"]["fixed_pp"] == 2.1
      and p["current"]["inv_pp"] == 1.64
      and p["current"]["inv_percentile"] == 80.5
      and p["current"]["nonres_pp"] == 2.22
      and p["current"]["equip_ip_pp"] == 1.95
      and p["current"]["resid_pp"] == -0.13
      and p["current"]["total_i_pp"] == 3.74
      and p["current"]["gdp_pct"] == 4.3
      and p["current"]["bucket_now"] == "Inventarios >0,5 pp")
check("inventarios no anuncian: forward SPY 0,002, identidad 0,01 pp, 313t",
      p["current"]["corr_forward_spy"] == 0.002
      and p["current"]["identity_total_max_err_pp"] == 0.01
      and p["current"]["inv_median_pp"] == -0.02
      and p["buckets"][3]["spy_fwd4_median_pct"] == 13.76
      and sum(b["quarters"] for b in p["buckets"]) == 313
      and p["scenario_grid"][-1]["bucket"] == "Inventarios >0,5 pp")

c = load("blockchain_summary.json")
check("BLOK 1,254x CAGR 4,33% vs BKCH -13,65% vs QQQ 12,36% vs SPY 11,57%",
      c["current"]["blok"]["multiple"] == 1.254
      and c["current"]["blok"]["cagr_pct"] == 4.33
      and c["current"]["bkch"]["cagr_pct"] == -13.65
      and c["current"]["qqq"]["cagr_pct"] == 12.36
      and c["current"]["spy"]["cagr_pct"] == 11.57
      and c["current"]["months"] == 64
      and c["current"]["start"] == "2021-07-14")
check("beta cripto: corr 0,958, betas SPY 2,195/3,656, BITQ propio 0,721x",
      c["current"]["corr_blok_bkch"] == 0.958
      and c["current"]["beta_blok_spy"] == 2.195
      and c["current"]["beta_bkch_spy"] == 3.656
      and c["current"]["bkch"]["max_dd_monthly_pct"] == -89.6
      and c["current"]["bitq_own"]["multiple"] == 0.721
      and c["current"]["bitq_own_start"] == "2021-05-12"
      and c["current"]["fees_pct"] == {"BLOK": 0.7, "BKCH": 0.5}
      and c["scenario_grid"][3]["cagr_pct"] == -3.23
      and c["eras"][1]["spy_pct"] == 48.3)

v = load("smallcap_summary.json")
check("IJR 8,05x CAGR 9,57% vs VB 9,6% vs SPY 10,5%, comisiones 0,06/0,03",
      v["current"]["ijr"]["multiple"] == 8.05
      and v["current"]["ijr"]["cagr_pct"] == 9.57
      and v["current"]["vb"]["cagr_pct"] == 9.6
      and v["current"]["spy"]["cagr_pct"] == 10.5
      and v["current"]["months"] == 274
      and v["current"]["start"] == "2004-01-30"
      and v["current"]["fees_pct"] == {"IJR": 0.06, "VB": 0.03})
check("small = beta: corr 0,978, betas SPY 1,138/1,177, vol dif. 4,027%",
      v["current"]["corr_ijr_vb"] == 0.978
      and v["current"]["beta_ijr_spy"] == 1.138
      and v["current"]["beta_vb_spy"] == 1.177
      and v["current"]["tracking_te_pct"] == 4.027
      and v["current"]["ijr_win_months_pct"] == 49.3
      and v["current"]["ijr_dist_growth_pct"] == 10.85
      and v["current"]["vb_dist_growth_pct"] == 9.8
      and v["scenario_grid"][3]["cagr_pct"] == 9.6
      and v["eras"][0]["ijr_pct"] == 26.2)

# notebooks ola 34
for nb_name in ("composicion_pce_e_inventarios_fija.ipynb",
                "blockchain_y_smallcap.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 34: todo OK")
sys.exit(1 if FAIL else 0)
