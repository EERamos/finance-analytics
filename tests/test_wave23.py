#!/usr/bin/env python3
"""Tests ola 23: pedidos core de capex, pipeline PPI, defensa
ITA/XAR ante tipos, baja volatilidad USMV/SPLV en vivo.
Uso: .venv/bin/python tests/test_wave23.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import capex_orders as cx
import ppi_pipeline as pp
import defense_rates as df
import low_vol_live as lv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("capex sintético: brecha y buckets -5/0/5",
      cx.orders_shipments_gap(14.27, 8.34) == 5.93
      and cx.bucket_of(-5.01) == "Contracción (<−5%)"
      and cx.bucket_of(-5) == "Plano (−5–0%)"
      and cx.bucket_of(0) == "Crecimiento (0–5%)"
      and cx.bucket_of(5) == "Boom (>5%)")
check("PPI sintético: brecha y buckets 0/3/6",
      pp.pipeline_gap(12.79, 4.08) == 8.71
      and pp.bucket_of(-0.01) == "Deflación PPI (<0%)"
      and pp.bucket_of(0) == "Suave (0–3%)"
      and pp.bucket_of(3) == "Caliente (3–6%)"
      and pp.bucket_of(6) == "Shock (>6%)")
check("beta sintética ITA: retorno = 3,015 x Δ10a; captura",
      df.slope_to(pd.Series([3.015, -6.03, 9.045, -12.06]),
                  pd.Series([1.0, -2.0, 3.0, -4.0])) == 3.015
      and df.implied_return(3.015, 1) == 3.02
      and df.implied_return(-4.64, -0.5) == 2.32
      and df.capture(pd.Series([5.0, -5.0]),
                     pd.Series([10.0, -10.0]))["down_capture"] == 0.5
      and df.bucket_of(-0.3) == "10a cae >0,25 pp")
check("mezcla USMV sintética: 50/50 de +10% y 0% = +5% mensual",
      lv.mix_stats(pd.DataFrame({"USMV": [10.0], "SPLV": [0.0]}),
                   50)["multiple"] == 1.05
      and lv.beta_to(pd.Series([1.366, -2.732]),
                     pd.Series([2.0, -4.0])) == 0.683)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

c = load("capex_summary.json")
check("capex +14,27% i.a. p96,8, envíos +8,34%, duraderos +10,52%",
      c["current"]["new_yoy_pct"] == 14.27
      and c["current"]["new_yoy_percentile"] == 96.8
      and c["current"]["ship_yoy_pct"] == 8.34
      and c["current"]["dg_yoy_pct"] == 10.52
      and c["current"]["neworder_musd"] == 89477
      and c["current"]["asof"] == "2026-10-31"
      and c["current"]["bucket_now"] == "Boom (>5%)")
check("bolsa adelanta: corr contemp 0,496, forward -0,009, rezago -4",
      c["current"]["corr_contemp"] == 0.496
      and c["current"]["corr_forward12"] == -0.009
      and c["current"]["best_lag_months"] == -4
      and c["current"]["best_lag_corr"] == 0.602
      and c["buckets"][1]["spy_fwd12_median_pct"] == 18.39
      and c["buckets"][3]["recession_share_pct"] == 5.2
      and sum(b["months"] for b in c["buckets"]) == 391
      and c["scenario_grid"][-1]["bucket"] == "Boom (>5%)")

p = load("ppi_summary.json")
check("PPI +12,79% p90, demanda final +6,52%, IPC +4,08%, brecha 8,71",
      p["current"]["ppiaco_yoy_pct"] == 12.79
      and p["current"]["ppiaco_percentile"] == 90.0
      and p["current"]["ppifis_yoy_pct"] == 6.52
      and p["current"]["ppifes_yoy_pct"] == 5.04
      and p["current"]["cpi_yoy_pct"] == 4.08
      and p["current"]["cpi_latest_pct"] == 3.73
      and p["current"]["gap_pp"] == 8.71
      and p["current"]["asof"] == "2026-10-31")
check("shock PPI: IPC +12m 5,9% con cambio -0,91 pp (reversión)",
      p["buckets"][3]["cpi_fwd12_median_pct"] == 5.9
      and p["buckets"][3]["cpi_chg12_median_pp"] == -0.91
      and p["buckets"][0]["cpi_fwd12_median_pct"] == 2.02
      and sum(b["months"] for b in p["buckets"]) == 826
      and p["current"]["corr_contemp"] == 0.756
      and p["current"]["best_lag_months"] == 1
      and p["scenario_grid"][-1]["bucket"] == "Shock (>6%)")

d = load("defense_summary.json")
check("ITA 9,262x CAGR 15,81% vs XAR 10,59x 16,83% vs SPY 15,07%",
      d["current"]["ita"]["multiple"] == 9.262
      and d["current"]["ita"]["cagr_pct"] == 15.81
      and d["current"]["xar"]["multiple"] == 10.59
      and d["current"]["xar"]["cagr_pct"] == 16.83
      and d["current"]["spy"]["cagr_pct"] == 15.07
      and d["current"]["months"] == 182
      and d["current"]["start"] == "2011-09-29"
      and d["current"]["y10_pct"] == 4.97)
check("beta plena: a SPY 0,977/1,092; a Δ10a +3,015 completa, -4,64 rodante",
      d["current"]["beta_ita_spy"] == 0.977
      and d["current"]["beta_xar_spy"] == 1.092
      and d["current"]["beta_ita_10"] == 3.015
      and d["current"]["beta_roll36"] == -4.64
      and d["current"]["ita_capture"]["down_capture"] == 0.787
      and sum(b["months"] for b in d["buckets"]) == 182
      and d["eras"][2]["beta_ita_10"] == -5.43
      and d["current"]["ita_long"]["max_dd_monthly_pct"] == -53.8
      and d["scenario_grid"][-1]["xar_implied_beta_pct"] == 1.76)

l = load("lowvol_summary.json")
check("USMV 5,208x CAGR 11,56% vol 11,16% vs SPLV 10,27% vs SPY 14,38%",
      l["current"]["usmv"]["multiple"] == 5.208
      and l["current"]["usmv"]["cagr_pct"] == 11.56
      and l["current"]["usmv"]["vol_pct"] == 11.16
      and l["current"]["splv"]["cagr_pct"] == 10.27
      and l["current"]["spy"]["cagr_pct"] == 14.38
      and l["current"]["spy"]["vol_pct"] == 13.84
      and l["current"]["months"] == 181
      and l["current"]["start"] == "2011-10-20")
check("menos vol pagando CAGR: betas 0,683/0,611, captura 0,727/0,638",
      l["current"]["beta_usmv_spy"] == 0.683
      and l["current"]["beta_splv_spy"] == 0.611
      and l["current"]["usmv_capture"]["up_capture"] == 0.727
      and l["current"]["usmv_capture"]["down_capture"] == 0.638
      and l["current"]["vol_ratio_usmv"] == 0.806
      and l["current"]["excess36_pct"] == -15.63
      and l["current"]["worst_decile_usmv_median_pct"] == -4.13
      and l["scenario_grid"][3]["cagr_pct"] == 10.94
      and l["eras"][2]["usmv_pct"] == 48.6
      and l["eras"][2]["spy_pct"] == 89.0)

# notebooks ola 23
for nb_name in ("capex_y_pipeline_ppi.ipynb",
                "defensa_y_baja_volatilidad.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 23: todo OK")
sys.exit(1 if FAIL else 0)
