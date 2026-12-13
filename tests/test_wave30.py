#!/usr/bin/env python3
"""Tests ola 30: impuestos estatales/locales, precios de comercio
bienes/servicios, cannabis MSOS/YOLO, valor large VTV/IVE.
Uso: .venv/bin/python tests/test_wave30.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import state_local_taxes as sl
import trade_prices_goods_services as px
import cannabis_msos_yolo as cn
import value_large_vtv_ive as vt

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("impuestos sintético: 2813,6/33056,203 = 8,51% y buckets 6,5/7,5/8,5%",
      sl.share_pct(2813.601, 33056.203) == 8.51
      and sl.bucket_of(6.49) == "Impuestos E/L <6,5% PIB"
      and sl.bucket_of(6.5) == "6,5–7,5%"
      and sl.bucket_of(7.5) == "7,5–8,5%"
      and sl.bucket_of(8.5) == "Impuestos E/L >8,5% PIB")
check("precios sintético: términos 132,56/119,287 = 111,13 y buckets",
      px.terms_of_trade(132.56, 119.287) == 111.13
      and px.bucket_of(-5.01) == "Precio imp. bienes <-5% i.a."
      and px.bucket_of(-5) == "-5–0%"
      and px.bucket_of(0) == "0–5%"
      and px.bucket_of(5) == "Precio imp. bienes >5% i.a.")
check("mezcla MSOS sintética: 50/50 de +10% y 0% = +5% mensual, sin dist base",
      cn.mix_stats(pd.DataFrame({"MSOS": [10.0], "YOLO": [0.0]}),
                   50)["multiple"] == 1.05
      and cn.beta_to(pd.Series([2.866, -5.732]),
                     pd.Series([2.0, -4.0])) == 1.433
      and cn.dist_growth(pd.DataFrame(
          {"MSOS_dist": [0.0, 0.0]},
          index=pd.to_datetime(["2022-06-30", "2025-06-30"])),
          "MSOS") is None)
check("mezcla VTV sintética: 50/50 de +10% y 0% = +5% mensual",
      vt.mix_stats(pd.DataFrame({"VTV": [10.0], "IVE": [0.0]}),
                   50)["multiple"] == 1.05
      and vt.beta_to(pd.Series([1.856, -3.712]),
                     pd.Series([2.0, -4.0])) == 0.928)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("statelocaltax_summary.json")
check("impuestos E/L 8,51% PIB p42,3, propiedad 29,34%, ventas 23,34%",
      s["current"]["tax_gdp_pct"] == 8.51
      and s["current"]["tax_gdp_percentile"] == 42.3
      and s["current"]["prop_share_pct"] == 29.34
      and s["current"]["sales_share_pct"] == 23.34
      and s["current"]["pers_share_pct"] == 23.87
      and s["current"]["corp_share_pct"] == 7.03
      and s["current"]["tax_gdp_max_pct"] == 9.69
      and s["current"]["asof"] == "2026-09-30"
      and s["current"]["bucket_now"] == "Impuestos E/L >8,5% PIB")
check("impuestos no anuncia: forward SPY -0,125, buckets bajos sin SPY, 314t",
      s["current"]["corr_forward_spy"] == -0.125
      and s["current"]["corr_prop_pers_share"] == -0.955
      and s["buckets"][0]["spy_fwd4_median_pct"] is None
      and s["buckets"][3]["spy_fwd4_median_pct"] == 15.03
      and sum(b["quarters"] for b in s["buckets"]) == 314
      and s["scenario_grid"][-1]["bucket"] == "Impuestos E/L >8,5% PIB")

p = load("tradeprices_summary.json")
check("precios: M bienes +8,94% p86,3, M servicios +4,37%, términos 111,13",
      p["current"]["imp_goods_yoy_pct"] == 8.94
      and p["current"]["imp_goods_percentile"] == 86.3
      and p["current"]["exp_goods_yoy_pct"] == 9.95
      and p["current"]["imp_services_yoy_pct"] == 4.37
      and p["current"]["exp_services_yoy_pct"] == 5.96
      and p["current"]["terms_goods"] == 111.13
      and p["current"]["terms_services"] == 106.91
      and p["current"]["bucket_now"] == "Precio imp. bienes >5% i.a.")
check("precios no anuncia: forward SPY -0,21, bucket >5% SPY +10,97%, 310t",
      p["current"]["corr_forward_spy"] == -0.21
      and p["current"]["corr_imp_goods_services_yoy"] == 0.752
      and p["buckets"][3]["spy_fwd4_median_pct"] == 10.97
      and sum(b["quarters"] for b in p["buckets"]) == 310
      and p["scenario_grid"][-1]["bucket"] == "Precio imp. bienes >5% i.a.")

c = load("cannabis_summary.json")
check("MSOS 0,157x CAGR -25,93% vs YOLO -20,89% vs MJ -23,74% vs SPY 15,04%",
      c["current"]["msos"]["multiple"] == 0.157
      and c["current"]["msos"]["cagr_pct"] == -25.93
      and c["current"]["yolo"]["cagr_pct"] == -20.89
      and c["current"]["mj"]["cagr_pct"] == -23.74
      and c["current"]["spy"]["cagr_pct"] == 15.04
      and c["current"]["months"] == 74
      and c["current"]["start"] == "2020-09-02")
check("mismo beta cannabis: corr 0,931, betas SPY 1,433/1,448, DD -95%",
      c["current"]["corr_msos_yolo"] == 0.931
      and c["current"]["beta_msos_spy"] == 1.433
      and c["current"]["beta_yolo_spy"] == 1.448
      and c["current"]["msos"]["max_dd_monthly_pct"] == -95.0
      and c["current"]["yolo_own"]["cagr_pct"] == -25.73
      and c["current"]["msos_dist_growth_pct"] is None
      and c["scenario_grid"][3]["cagr_pct"] == -22.73
      and c["eras"][2]["spy_pct"] == 56.7)

v = load("valuelarge_summary.json")
check("VTV 8,173x CAGR 9,64% vs IVE 8,91% vs IWD 9,04% vs SPY 10,5%",
      v["current"]["vtv"]["multiple"] == 8.173
      and v["current"]["vtv"]["cagr_pct"] == 9.64
      and v["current"]["ive"]["cagr_pct"] == 8.91
      and v["current"]["iwd"]["cagr_pct"] == 9.04
      and v["current"]["spy"]["cagr_pct"] == 10.5
      and v["current"]["months"] == 274
      and v["current"]["start"] == "2004-01-30")
check("valor large = beta: corr 0,987, betas SPY 0,928/0,978, IVE propio 2000",
      v["current"]["corr_vtv_ive"] == 0.987
      and v["current"]["beta_vtv_spy"] == 0.928
      and v["current"]["beta_ive_spy"] == 0.978
      and v["current"]["corr_vtv_iwd"] == 0.992
      and v["current"]["ive_own"]["max_dd_monthly_pct"] == -56.7
      and v["current"]["vtv_dist_growth_pct"] == 7.85
      and v["current"]["ive_dist_growth_pct"] == 6.98
      and v["scenario_grid"][3]["cagr_pct"] == 9.28
      and v["eras"][0]["vtv_pct"] == 14.7)

# notebooks ola 30
for nb_name in ("impuestos_y_precios_comercio.ipynb",
                "cannabis_y_valor_large.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 30: todo OK")
sys.exit(1 if FAIL else 0)
