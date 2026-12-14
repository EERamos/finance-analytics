#!/usr/bin/env python3
"""Tests ola 31: impuestos federales, volúmenes de comercio
bienes/servicios, crecimiento large VUG/IVW.
Uso: .venv/bin/python tests/test_wave31.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import federal_tax_composition as ft
import trade_volumes_goods_services as tv
import growth_large_vug_ivw as gg

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("impuestos fed. sintético: 3839,719/33056,203 = 11,62% y buckets",
      ft.share_pct(3839.719, 33056.203) == 11.62
      and ft.bucket_of(9.49) == "Impuestos fed. <9,5% PIB"
      and ft.bucket_of(9.5) == "9,5–11%"
      and ft.bucket_of(11) == "11–12,5%"
      and ft.bucket_of(12.5) == "Impuestos fed. >12,5% PIB")
check("volúmenes sintético: ratio 118,53/141,92 = 83,52 y buckets",
      tv.volume_ratio(118.53, 141.92) == 83.52
      and tv.bucket_of(-5.01) == "Volumen imp. bienes <-5% i.a."
      and tv.bucket_of(-5) == "-5–0%"
      and tv.bucket_of(0) == "0–5%"
      and tv.bucket_of(5) == "Volumen imp. bienes >5% i.a.")
check("mezcla VUG sintética: 50/50 de +10% y 0% = +5% mensual",
      gg.mix_stats(pd.DataFrame({"VUG": [10.0], "IVW": [0.0]}),
                   50)["multiple"] == 1.05
      and gg.beta_to(pd.Series([2.16, -4.32]),
                     pd.Series([2.0, -4.0])) == 1.08)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("fedtax_summary.json")
check("impuestos fed. 11,62% PIB p52,4, personales 71,32%, aduanas 7,17%",
      s["current"]["tax_gdp_pct"] == 11.62
      and s["current"]["tax_gdp_percentile"] == 52.4
      and s["current"]["pers_share_pct"] == 71.32
      and s["current"]["corp_share_pct"] == 17.55
      and s["current"]["customs_share_pct"] == 7.17
      and s["current"]["social_receipts_pct"] == 34.01
      and s["current"]["tax_gdp_max_pct"] == 17.15
      and s["current"]["asof"] == "2026-09-30"
      and s["current"]["bucket_now"] == "11–12,5%")
check("impuestos fed. no anuncia: forward SPY -0,198, bucket alto 6t SPY, 314t",
      s["current"]["corr_forward_spy"] == -0.198
      and s["current"]["corr_pers_corp_share"] == -0.97
      and s["buckets"][3]["spy_quarters"] == 6
      and s["buckets"][3]["spy_fwd4_median_pct"] == -6.17
      and sum(b["quarters"] for b in s["buckets"]) == 314
      and s["scenario_grid"][-1]["bucket"] == "Impuestos fed. >12,5% PIB")

p = load("tradevolumes_summary.json")
check("volúmenes: M bienes +13,71% p82,2, M servicios -2,3%, ratio 83,52",
      p["current"]["imp_goods_yoy_pct"] == 13.71
      and p["current"]["imp_goods_percentile"] == 82.2
      and p["current"]["exp_goods_yoy_pct"] == 4.4
      and p["current"]["imp_services_yoy_pct"] == -2.3
      and p["current"]["exp_services_yoy_pct"] == -1.82
      and p["current"]["volratio_goods"] == 83.52
      and p["current"]["volratio_services"] == 86.72
      and p["current"]["bucket_now"] == "Volumen imp. bienes >5% i.a.")
check("volúmenes no anuncia: forward SPY -0,077, bucket >5% SPY +13,62%, 310t",
      p["current"]["corr_forward_spy"] == -0.077
      and p["current"]["corr_imp_goods_services_yoy"] == 0.321
      and p["buckets"][3]["spy_fwd4_median_pct"] == 13.62
      and sum(b["quarters"] for b in p["buckets"]) == 310
      and p["scenario_grid"][-1]["bucket"] == "Volumen imp. bienes >5% i.a.")

v = load("growthlarge_summary.json")
check("VUG 12,512x CAGR 11,7% vs IVW 11,47% vs IWF 11,46% vs SPY 10,5%",
      v["current"]["vug"]["multiple"] == 12.512
      and v["current"]["vug"]["cagr_pct"] == 11.7
      and v["current"]["ivw"]["cagr_pct"] == 11.47
      and v["current"]["iwf"]["cagr_pct"] == 11.46
      and v["current"]["spy"]["cagr_pct"] == 10.5
      and v["current"]["months"] == 274
      and v["current"]["start"] == "2004-01-30")
check("crecimiento large = beta: corr 0,987, betas SPY 1,08/1,022, IVW propio 2000",
      v["current"]["corr_vug_ivw"] == 0.987
      and v["current"]["beta_vug_spy"] == 1.08
      and v["current"]["beta_ivw_spy"] == 1.022
      and v["current"]["corr_vug_iwf"] == 0.994
      and v["current"]["ivw_own"]["max_dd_monthly_pct"] == -53.4
      and v["current"]["vug_dist_growth_pct"] == 7.29
      and v["current"]["ivw_dist_growth_pct"] == 5.34
      and v["scenario_grid"][3]["cagr_pct"] == 11.6
      and v["eras"][0]["vug_pct"] == 14.3)

# notebooks ola 31
for nb_name in ("impuestos_federales_y_volumenes_comercio.ipynb",
                "crecimiento_large.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 31: todo OK")
sys.exit(1 if FAIL else 0)
