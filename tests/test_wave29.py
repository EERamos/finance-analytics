#!/usr/bin/env python3
"""Tests ola 29: ingresos/gasto público sobre PIB, apertura
comercial bruta, espacio UFO/ARKX, calidad large QUAL/SPHQ.
Uso: .venv/bin/python tests/test_wave29.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import government_receipts_outlays as gv
import trade_openness_gdp as op
import space_ufo_arkx as uf
import largecap_quality_qual_sphq as lq

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("gobierno sintético: 6096,99/33056,203 = 18,44% y buckets 20/23/26%",
      gv.share_pct(6096.99, 33056.203) == 18.44
      and gv.bucket_of(19.99) == "Gasto federal <20% PIB"
      and gv.bucket_of(20) == "20–23%"
      and gv.bucket_of(23) == "23–26%"
      and gv.bucket_of(26) == "Gasto federal >26% PIB")
check("apertura sintética: (3755+4965,414)/33056,203 = 26,38% y buckets",
      op.openness_pct(3754.999, 4965.414, 33056.203) == 26.38
      and op.bucket_of(17.99) == "Apertura <18% PIB"
      and op.bucket_of(18) == "18–24%"
      and op.bucket_of(24) == "24–28%"
      and op.bucket_of(28) == "Apertura >28% PIB")
check("mezcla UFO sintética: 50/50 de +10% y 0% = +5% mensual, ARKX sin dist",
      uf.mix_stats(pd.DataFrame({"UFO": [10.0], "ARKX": [0.0]}),
                   50)["multiple"] == 1.05
      and uf.beta_to(pd.Series([2.518, -5.036]),
                     pd.Series([2.0, -4.0])) == 1.259
      and uf.dist_growth(pd.DataFrame(
          {"ARKX_dist": [0.0, 0.0]},
          index=pd.to_datetime(["2022-06-30", "2025-06-30"])),
          "ARKX") is None)
check("mezcla QUAL sintética: 50/50 de +10% y 0% = +5% mensual",
      lq.mix_stats(pd.DataFrame({"QUAL": [10.0], "SPHQ": [0.0]}),
                   50)["multiple"] == 1.05
      and lq.beta_to(pd.Series([1.98, -3.96]),
                     pd.Series([2.0, -4.0])) == 0.99)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

g = load("govflows_summary.json")
check("gasto federal 23,91% PIB p91,8, ingresos 18,44%, estatal/local 14,0%",
      g["current"]["fed_exp_share_pct"] == 23.91
      and g["current"]["fed_exp_percentile"] == 91.8
      and g["current"]["fed_rec_share_pct"] == 18.44
      and g["current"]["sl_exp_share_pct"] == 14.0
      and g["current"]["gross_exp_share_pct"] == 37.91
      and g["current"]["fed_exp_max_pct"] == 44.55
      and g["current"]["asof"] == "2026-09-30"
      and g["current"]["bucket_now"] == "23–26%")
check("gobierno no anuncia: forward SPY 0,124, bucket >26% solo 6t, 314t",
      g["current"]["corr_forward_spy"] == 0.124
      and g["current"]["corr_exp_rec_share"] == 0.246
      and g["buckets"][3]["quarters"] == 6
      and g["buckets"][3]["spy_fwd4_median_pct"] == 2.42
      and sum(b["quarters"] for b in g["buckets"]) == 314
      and g["scenario_grid"][-1]["bucket"] == "Gasto federal >26% PIB")

o = load("tradeopenness_summary.json")
check("apertura 26,38% PIB p83,7, X 11,36% M 15,02%, neto -3,66%",
      o["current"]["openness_pct"] == 26.38
      and o["current"]["openness_percentile"] == 83.7
      and o["current"]["exp_share_pct"] == 11.36
      and o["current"]["imp_share_pct"] == 15.02
      and o["current"]["net_share_pct"] == -3.66
      and o["current"]["goods_balance_share_pct"] == -4.78
      and o["current"]["services_balance_share_pct"] == 1.12
      and o["current"]["bucket_now"] == "24–28%")
check("apertura no anuncia: corr neto -0,837, forward SPY -0,115, bucket <18 sin SPY",
      o["current"]["corr_openness_net"] == -0.837
      and o["current"]["corr_forward_spy"] == -0.115
      and o["buckets"][0]["spy_fwd4_median_pct"] is None
      and o["buckets"][0]["spy_quarters"] == 0
      and sum(b["quarters"] for b in o["buckets"]) == 314
      and o["scenario_grid"][-1]["bucket"] == "Apertura >28% PIB")

s = load("space_summary.json")
check("UFO 1,511x CAGR 7,56% vs ARKX 5,34% vs ROKT 17,69% vs SPY 12,91%",
      s["current"]["ufo"]["multiple"] == 1.511
      and s["current"]["ufo"]["cagr_pct"] == 7.56
      and s["current"]["arkx"]["cagr_pct"] == 5.34
      and s["current"]["rokt"]["cagr_pct"] == 17.69
      and s["current"]["spy"]["cagr_pct"] == 12.91
      and s["current"]["months"] == 68
      and s["current"]["start"] == "2021-03-30")
check("mismo beta espacial: corr 0,844, betas ROKT 1,259/1,022, ARKX sin dist",
      s["current"]["corr_ufo_arkx"] == 0.844
      and s["current"]["beta_ufo_rokt"] == 1.259
      and s["current"]["beta_arkx_rokt"] == 1.022
      and s["current"]["arkx"]["max_dd_monthly_pct"] == -41.2
      and s["current"]["ufo_own"]["cagr_pct"] == 7.08
      and s["current"]["arkx_dist_growth_pct"] is None
      and s["scenario_grid"][3]["cagr_pct"] == 6.83
      and s["eras"][2]["rokt_pct"] == 68.1)

q = load("largecapquality_summary.json")
check("QUAL 5,262x CAGR 13,26% vs SPHQ 13,45% vs MTUM 13,75% vs SPY 13,53%",
      q["current"]["qual"]["multiple"] == 5.262
      and q["current"]["qual"]["cagr_pct"] == 13.26
      and q["current"]["sphq"]["cagr_pct"] == 13.45
      and q["current"]["mtum"]["cagr_pct"] == 13.75
      and q["current"]["spy"]["cagr_pct"] == 13.53
      and q["current"]["months"] == 160
      and q["current"]["start"] == "2013-07-18")
check("calidad large = beta: corr 0,958, betas SPY 0,99/0,904, SPHQ propio GFC",
      q["current"]["corr_qual_sphq"] == 0.958
      and q["current"]["beta_qual_spy"] == 0.99
      and q["current"]["beta_sphq_spy"] == 0.904
      and q["current"]["corr_qual_mtum"] == 0.818
      and q["current"]["sphq_own"]["max_dd_monthly_pct"] == -53.8
      and q["current"]["qual_dist_growth_pct"] == 6.69
      and q["current"]["sphq_dist_growth_pct"] == 7.2
      and q["scenario_grid"][3]["cagr_pct"] == 13.38
      and q["eras"][0]["qual_pct"] == 123.5)

# notebooks ola 29
for nb_name in ("gobierno_y_apertura_comercial.ipynb",
                "espacio_y_calidad_large.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 29: todo OK")
sys.exit(1 if FAIL else 0)
