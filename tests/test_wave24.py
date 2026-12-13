#!/usr/bin/env python3
"""Tests ola 24: términos de intercambio, ventas de autos,
semiconductores SMH/SOXX + SOXL, crecimiento de dividendo DGRO/VIG.
Uso: .venv/bin/python tests/test_wave24.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import terms_of_trade as tt
import auto_sales as au
import semiconductors_beta as sc
import dividend_growth_dgro as dg

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("términos sintético: cociente y buckets -3/0/3",
      tt.terms_of_trade(172.9, 153.8) == 112.42
      and tt.bucket_of(-3.01) == "Deterioro (<−3%)"
      and tt.bucket_of(-3) == "Suave (−3–0%)"
      and tt.bucket_of(0) == "Mejora (0–3%)"
      and tt.bucket_of(3) == "Mejora fuerte (>3%)")
check("autos sintético: cuota ligeros y buckets 13/15,5/17",
      au.light_share(15.71, 16.21) == 96.9
      and au.bucket_of(12.99) == "Deprimido (<13 M)"
      and au.bucket_of(13) == "Flojo (13–15,5 M)"
      and au.bucket_of(15.5) == "Normal (15,5–17 M)"
      and au.bucket_of(17) == "Caliente (>17 M)")
check("SOXL sintético: beta 2,966, alfa -2,3 pb, captura",
      sc.ols_daily(pd.Series([2.943, -5.955, 8.875]),
                   pd.Series([1.0, -2.0, 3.0]))["beta"] == 2.966
      and sc.implied_soxl(-2.3, 2.966, 5) == 14.81
      and sc.implied_soxl(-2.3, 2.966, -5) == -14.85
      and sc.capture(pd.Series([15.56, -14.93]),
                     pd.Series([10.0, -10.0]))["up_capture"] == 1.556)
check("mezcla DGRO sintética: 50/50 de +10% y 0% = +5% mensual",
      dg.mix_stats(pd.DataFrame({"DGRO": [10.0], "VIG": [0.0]}),
                   50)["multiple"] == 1.05
      and dg.beta_to(pd.Series([1.706, -3.412]),
                     pd.Series([2.0, -4.0])) == 0.853)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

t = load("termstrade_summary.json")
check("términos 112,42 p99,8, +3,39% i.a. 2026-09, exp +11,76% imp +8,1%",
      t["current"]["tot_index"] == 112.42
      and t["current"]["tot_percentile"] == 99.8
      and t["current"]["tot_yoy_pct"] == 3.39
      and t["current"]["yoy_asof"] == "2026-09-30"
      and t["current"]["export_yoy_pct"] == 11.76
      and t["current"]["import_yoy_pct"] == 8.1
      and t["current"]["asof"] == "2026-10-31"
      and t["current"]["bucket_now"] == "Mejora fuerte (>3%)")
check("términos: corr IPC -0,281, dólar +0,542, deterioro recesión 34,2%",
      t["current"]["corr_tot_cpi"] == -0.281
      and t["current"]["corr_tot_dollar"] == 0.542
      and t["current"]["corr_tot_balance"] == -0.049
      and t["buckets"][0]["recession_share_pct"] == 34.2
      and t["buckets"][3]["cpi_chg12_median_pp"] == 0.89
      and sum(b["months"] for b in t["buckets"]) == 449
      and t["scenario_grid"][-1]["bucket"] == "Mejora fuerte (>3%)")

a = load("autosales_summary.json")
check("autos 16,21 M SAAR, media 3m 16,27 p64,4, producción +6,97%",
      a["current"]["total_saar_m"] == 16.21
      and a["current"]["total3_saar_m"] == 16.27
      and a["current"]["total3_percentile"] == 64.4
      and a["current"]["prod_yoy_pct"] == 6.97
      and a["current"]["sentiment"] == 48.0
      and a["current"]["asof"] == "2026-11-30"
      and a["current"]["bucket_now"] == "Normal (15,5–17 M)")
check("autos coincide: corr sentimiento 0,461, forward SPY -0,231",
      a["current"]["corr_sales_sent_yoy"] == 0.461
      and a["current"]["corr_forward_spy"] == -0.231
      and a["current"]["dealer_yoy_pct"] == 2.11
      and a["current"]["used_px_yoy_pct"] == -4.92
      and a["buckets"][3]["spy_fwd12_median_pct"] == 9.43
      and a["buckets"][0]["prod_fwd6_median_pct"] == 18.42
      and sum(b["months"] for b in a["buckets"]) == 395
      and a["scenario_grid"][-1]["bucket"] == "Caliente (>17 M)")

s = load("semiconductors_summary.json")
check("SMH 22,7x CAGR 13,12% vs SOXX 20,467x 12,66% vs SPY 9,3%",
      s["current"]["smh"]["multiple"] == 22.7
      and s["current"]["smh"]["cagr_pct"] == 13.12
      and s["current"]["soxx"]["multiple"] == 20.467
      and s["current"]["soxx"]["cagr_pct"] == 12.66
      and s["current"]["spy"]["cagr_pct"] == 9.3
      and s["current"]["months"] == 304
      and s["current"]["start"] == "2001-07-13")
check("mismo riesgo: corr 0,983, betas 1,514/1,584, SOXL beta 2,966 R2 0,995",
      s["current"]["corr_smh_soxx"] == 0.983
      and s["current"]["beta_smh_spy"] == 1.514
      and s["current"]["beta_soxx_spy"] == 1.584
      and s["current"]["reg_soxx"]["beta"] == 2.966
      and s["current"]["reg_soxx"]["alpha_bp_day"] == -2.3
      and s["current"]["reg_soxx"]["r2"] == 0.995
      and s["current"]["reg_smh"]["beta"] == 3.064
      and s["current"]["soxl"]["max_dd_monthly_pct"] == -86.9
      and s["scenario_grid"][-1]["soxl_implied_pct"] == 14.81)

d = load("dgro_summary.json")
check("DGRO 4,219x CAGR 12,29% vol 13,6% vs VIG 11,78% vs SPY 13,06%",
      d["current"]["dgro"]["multiple"] == 4.219
      and d["current"]["dgro"]["cagr_pct"] == 12.29
      and d["current"]["dgro"]["vol_pct"] == 13.6
      and d["current"]["vig"]["cagr_pct"] == 11.78
      and d["current"]["spy"]["cagr_pct"] == 13.06
      and d["current"]["months"] == 149
      and d["current"]["start"] == "2014-06-12")
check("entrega: crec. dist. 8,41%/6,94%, betas 0,853/0,833, captura 0,888/0,841",
      d["current"]["dgro_dist_growth_pct"] == 8.41
      and d["current"]["vig_dist_growth_pct"] == 6.94
      and d["current"]["beta_dgro_spy"] == 0.853
      and d["current"]["beta_vig_spy"] == 0.833
      and d["current"]["dgro_capture"]["up_capture"] == 0.888
      and d["current"]["dgro_capture"]["down_capture"] == 0.841
      and d["current"]["corr_dgro_vig"] == 0.976
      and d["scenario_grid"][3]["cagr_pct"] == 12.05
      and d["eras"][2]["spy_pct"] == 89.0)

# notebooks ola 24
for nb_name in ("terminos_y_autos.ipynb",
                "semiconductores_y_dgro.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 24: todo OK")
sys.exit(1 if FAIL else 0)
