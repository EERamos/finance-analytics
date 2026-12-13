#!/usr/bin/env python3
"""Tests ola 37: recreación/transporte PCE, estructuras
manufactura/comercial, bancos regionales KRE/IAT,
aristócratas SDY/DVY.
Uso: .venv/bin/python tests/test_wave37.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_recreation_transport as pr
import structures_detail as es
import regional_banks_kre_iat as rb
import dividend_aristocrats_sdy_dvy as dv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("recreación sintético: 862,1/22338 = 3,86% y buckets",
      pr.share_pct(862.1, 22338.0) == 3.86
      and pr.bucket_of(2.99) == "Recreación <3% PCE"
      and pr.bucket_of(3) == "3–3,5%"
      and pr.bucket_of(3.5) == "3,5–4%"
      and pr.bucket_of(4) == "Recreación >4% PCE")
check("comercial sintético: 321,8/489,1 = 65,79% y buckets",
      es.share_pct(321.8, 489.1) == 65.79
      and es.bucket_of(54.99) == "Comercial <55% manuf.+comercial"
      and es.bucket_of(55) == "55–65%"
      and es.bucket_of(65) == "65–75%"
      and es.bucket_of(75) == "Comercial >75% manuf.+comercial")
check("mezcla KRE sintética: 50/50 de +10% y 0% = +5% mensual",
      rb.mix_stats(pd.DataFrame({"KRE": [10.0], "IAT": [0.0]}),
                   50)["multiple"] == 1.05
      and rb.beta_to(pd.Series([2.144, -4.288]),
                     pd.Series([2.0, -4.0])) == 1.072
      and rb.FEES_PCT == {"KRE": 0.35, "IAT": 0.37})
check("mezcla SDY sintética: 50/50 de +10% y 0% = +5% mensual",
      dv.mix_stats(pd.DataFrame({"SDY": [10.0], "DVY": [0.0]}),
                   50)["multiple"] == 1.05
      and dv.beta_to(pd.Series([1.638, -3.276]),
                     pd.Series([2.0, -4.0])) == 0.819
      and dv.FEES_PCT == {"SDY": 0.35, "DVY": 0.38})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcerec_summary.json")
check("recreación 3,86% p80,4, transporte 3,45% p87,8, juntos 7,31% PCE",
      s["current"]["rec_pce_pct"] == 3.86
      and s["current"]["rec_percentile"] == 80.4
      and s["current"]["trans_pce_pct"] == 3.45
      and s["current"]["trans_percentile"] == 87.8
      and s["current"]["rt_pce_pct"] == 7.31
      and s["current"]["rt_serv_pct"] == 10.61
      and s["current"]["asof"] == "2026-09-30"
      and s["current"]["bucket_now"] == "3,5–4%")
check("ocio no anuncia: forward SPY 0,006, bucket <3% 119t/1 SPY, 267t",
      s["current"]["corr_forward_spy"] == 0.006
      and s["current"]["rec_max_pct"] == 4.23
      and s["buckets"][0]["quarters"] == 119
      and s["buckets"][0]["spy_quarters"] == 1
      and s["buckets"][2]["spy_fwd4_median_pct"] == 15.0
      and sum(b["quarters"] for b in s["buckets"]) == 267
      and s["scenario_grid"][-1]["bucket"] == "Recreación >4% PCE")

p = load("manufcomm_summary.json")
check("manufactura 17,16% estructuras, comercial 33,0%, resto 49,85%",
      p["current"]["manuf_structtot_pct"] == 17.16
      and p["current"]["comm_structtot_pct"] == 33.0
      and p["current"]["other_structtot_pct"] == 49.85
      and p["current"]["comm_manufcomm_pct"] == 65.8
      and p["current"]["ratio_comm_manuf"] == 1.924
      and p["current"]["comm_percentile"] == 29.8
      and p["current"]["manuf_yoy_pct"] == -19.88
      and p["current"]["bucket_now"] == "65–75%")
check("comercial mínimo 2024, forward SPY -0,312, bucket <55% 5t, 271t",
      p["current"]["corr_forward_spy"] == -0.312
      and p["current"]["comm_min_pct"] == 53.43
      and p["current"]["comm_min_date"] == "2024-09-30"
      and p["buckets"][0]["quarters"] == 5
      and p["buckets"][3]["spy_fwd4_median_pct"] == 5.15
      and sum(b["quarters"] for b in p["buckets"]) == 271
      and p["scenario_grid"][-1]["bucket"]
      == "Comercial >75% manuf.+comercial")

c = load("regionalbanks_summary.json")
check("KRE 2,357x CAGR 4,29% vs IAT 3,42% vs SPY 10,94% vs XLF 5,9%",
      c["current"]["kre"]["multiple"] == 2.357
      and c["current"]["kre"]["cagr_pct"] == 4.29
      and c["current"]["iat"]["cagr_pct"] == 3.42
      and c["current"]["spy"]["cagr_pct"] == 10.94
      and c["current"]["xlf"]["cagr_pct"] == 5.9
      and c["current"]["months"] == 245
      and c["current"]["start"] == "2006-06-22")
check("beta regional: corr 0,964, betas SPY 1,072/1,092, IAT propio 1,981x",
      c["current"]["corr_kre_iat"] == 0.964
      and c["current"]["beta_kre_spy"] == 1.072
      and c["current"]["beta_iat_spy"] == 1.092
      and c["current"]["kre"]["max_dd_monthly_pct"] == -60.3
      and c["current"]["iat_own"]["multiple"] == 1.981
      and c["current"]["iat_own_start"] == "2006-05-05"
      and c["current"]["fees_pct"] == {"KRE": 0.35, "IAT": 0.37}
      and c["scenario_grid"][3]["cagr_pct"] == 3.91
      and c["eras"][1]["spy_pct"] == 266.1)

v = load("divaristocrats_summary.json")
check("SDY 6,242x CAGR 9,11% vs DVY 8,46% vs SPY 10,78%, comisiones 0,35/0,38",
      v["current"]["sdy"]["multiple"] == 6.242
      and v["current"]["sdy"]["cagr_pct"] == 9.11
      and v["current"]["dvy"]["cagr_pct"] == 8.46
      and v["current"]["spy"]["cagr_pct"] == 10.78
      and v["current"]["months"] == 252
      and v["current"]["start"] == "2005-11-15"
      and v["current"]["fees_pct"] == {"SDY": 0.35, "DVY": 0.38})
check("aristócratas: corr 0,961, betas 0,819/0,816, yield DVY mayor sin más retorno",
      v["current"]["corr_sdy_dvy"] == 0.961
      and v["current"]["beta_sdy_spy"] == 0.819
      and v["current"]["beta_dvy_spy"] == 0.816
      and v["current"]["sdy_dist_yield_pct"] == 2.39
      and v["current"]["dvy_dist_yield_pct"] == 3.52
      and v["current"]["sdy_dist_growth_pct"] == 5.02
      and v["current"]["dvy_dist_growth_pct"] == 7.65
      and v["scenario_grid"][3]["cagr_pct"] == 8.81
      and v["eras"][0]["sdy_pct"] == 1.0)

# notebooks ola 37
for nb_name in ("recreacion_transporte_y_estructuras.ipynb",
                "bancos_regionales_y_aristocratas.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 37: todo OK")
sys.exit(1 if FAIL else 0)
