#!/usr/bin/env python3
"""Tests ola 38: comida fuera/en casa PCE, IP software/I+D,
mercados de capitales KCE/IAI, alto dividendo SPHD/HDV.
Uso: .venv/bin/python tests/test_wave38.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_food_services_home as pr
import ip_software_rd as es
import capital_markets_kce_iai as rb
import high_dividend_sphd_hdv as dv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("comida sintético: 1587,8/3158 = 50,28% y buckets",
      pr.share_pct(1587.8, 3158.0) == 50.28
      and pr.bucket_of(34.99) == "Servicios <35% comida"
      and pr.bucket_of(35) == "35–45%"
      and pr.bucket_of(45) == "45–55%"
      and pr.bucket_of(55) == "Servicios >55% comida")
check("I+D sintético: 976,9/1812,6 = 53,89% y buckets",
      es.share_pct(976.9, 1812.6) == 53.89
      and es.bucket_of(39.99) == "I+D <40% software+I+D"
      and es.bucket_of(40) == "40–50%"
      and es.bucket_of(50) == "50–60%"
      and es.bucket_of(60) == "I+D >60% software+I+D")
check("mezcla KCE sintética: 50/50 de +10% y 0% = +5% mensual",
      rb.mix_stats(pd.DataFrame({"KCE": [10.0], "IAI": [0.0]}),
                   50)["multiple"] == 1.05
      and rb.beta_to(pd.Series([2.614, -5.228]),
                     pd.Series([2.0, -4.0])) == 1.307
      and rb.FEES_PCT == {"KCE": 0.35, "IAI": 0.37})
check("mezcla SPHD sintética: 50/50 de +10% y 0% = +5% mensual",
      dv.mix_stats(pd.DataFrame({"SPHD": [10.0], "HDV": [0.0]}),
                   50)["multiple"] == 1.05
      and dv.beta_to(pd.Series([1.502, -3.004]),
                     pd.Series([2.0, -4.0])) == 0.751
      and dv.FEES_PCT == {"SPHD": 0.30, "HDV": 0.08})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcefood_summary.json")
check("empate comida: servicios 7,11% PCE, en casa 7,03%, 50,28% comida",
      s["current"]["fserv_pce_pct"] == 7.11
      and s["current"]["fhome_pce_pct"] == 7.03
      and s["current"]["fserv_food_pct"] == 50.28
      and s["current"]["ratio_fserv_fhome"] == 1.011
      and s["current"]["fserv_food_percentile"] == 100.0
      and s["current"]["fhome_percentile"] == 0.4
      and s["current"]["asof"] == "2026-09-30"
      and s["current"]["bucket_now"] == "45–55%")
check("comida no anuncia: forward SPY 0,008, bucket >55% 0t, 267t",
      s["current"]["corr_forward_spy"] == 0.008
      and s["current"]["fhome_max_pct"] == 19.79
      and s["buckets"][0]["quarters"] == 96
      and s["buckets"][0]["spy_quarters"] == 1
      and s["buckets"][2]["spy_fwd4_median_pct"] == 15.85
      and s["buckets"][3]["quarters"] == 0
      and s["buckets"][3]["recession_share_pct"] is None
      and sum(b["quarters"] for b in s["buckets"]) == 267)

p = load("ipdetail_summary.json")
check("IP: software 43,24%, I+D 50,54%, originals 6,22%, I+D 53,89%",
      p["current"]["soft_iptot_pct"] == 43.24
      and p["current"]["rd_iptot_pct"] == 50.54
      and p["current"]["orig_iptot_pct"] == 6.22
      and p["current"]["rd_softrd_pct"] == 53.89
      and p["current"]["ratio_rd_soft"] == 1.169
      and p["current"]["rd_percentile"] == 7.0
      and p["current"]["rd_yoy_pct"] == 11.85
      and p["current"]["bucket_now"] == "50–60%")
check("I+D mínimo 2018, forward SPY 0,168, buckets <50% 0t, 267t",
      p["current"]["corr_forward_spy"] == 0.168
      and p["current"]["rd_min_pct"] == 52.91
      and p["current"]["rd_min_date"] == "2018-09-30"
      and p["buckets"][0]["quarters"] == 0
      and p["buckets"][1]["gdp_fwd4_median_pct"] is None
      and p["buckets"][2]["spy_fwd4_median_pct"] == 13.68
      and sum(b["quarters"] for b in p["buckets"]) == 267)

c = load("capmarkets_summary.json")
check("KCE 4,048x CAGR 7,06% vs IAI 8,31% vs SPY 10,91% vs XLF 5,85%",
      c["current"]["kce"]["multiple"] == 4.048
      and c["current"]["kce"]["cagr_pct"] == 7.06
      and c["current"]["iai"]["cagr_pct"] == 8.31
      and c["current"]["spy"]["cagr_pct"] == 10.91
      and c["current"]["xlf"]["cagr_pct"] == 5.85
      and c["current"]["months"] == 246
      and c["current"]["start"] == "2006-05-05")
check("beta Wall Street: corr 0,958, betas SPY 1,307/1,229, KCE propio",
      c["current"]["corr_kce_iai"] == 0.958
      and c["current"]["beta_kce_spy"] == 1.307
      and c["current"]["beta_iai_spy"] == 1.229
      and c["current"]["iai"]["max_dd_monthly_pct"] == -69.4
      and c["current"]["kce_own"]["multiple"] == 4.398
      and c["current"]["kce_own_start"] == "2005-11-15"
      and c["current"]["fees_pct"] == {"KCE": 0.35, "IAI": 0.37}
      and c["scenario_grid"][3]["cagr_pct"] == 7.74
      and c["eras"][1]["spy_pct"] == 266.1)

v = load("highdiv_summary.json")
check("SPHD 3,644x CAGR 9,62% vs HDV 10,66% vs SPY 14,33%, sin GFC",
      v["current"]["sphd"]["multiple"] == 3.644
      and v["current"]["sphd"]["cagr_pct"] == 9.62
      and v["current"]["hdv"]["cagr_pct"] == 10.66
      and v["current"]["spy"]["cagr_pct"] == 14.33
      and v["current"]["months"] == 169
      and v["current"]["start"] == "2012-10-26"
      and v["current"]["fees_pct"] == {"SPHD": 0.3, "HDV": 0.08})
check("alto dividendo: corr 0,919, betas 0,751/0,708, yield mayor sin más",
      v["current"]["corr_sphd_hdv"] == 0.919
      and v["current"]["beta_sphd_spy"] == 0.751
      and v["current"]["beta_hdv_spy"] == 0.708
      and v["current"]["sphd"]["vol_pct"] == 14.46
      and v["current"]["hdv"]["vol_pct"] == 13.62
      and v["current"]["sphd_dist_yield_pct"] == 4.92
      and v["current"]["hdv_dist_yield_pct"] == 3.46
      and v["scenario_grid"][3]["cagr_pct"] == 10.18
      and v["eras"][0]["sphd_pct"] == 129.9)

# notebooks ola 38
for nb_name in ("comida_pce_y_ip.ipynb",
                "mercados_capitales_y_alto_dividendo.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 38: todo OK")
sys.exit(1 if FAIL else 0)
