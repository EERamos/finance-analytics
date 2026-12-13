#!/usr/bin/env python3
"""Tests ola 19: condiciones NFCI, Phillips salarial, mineras de
oro GDX vs GLD, SCHD vs SPY.
Uso: .venv/bin/python tests/test_wave19.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import financial_conditions as nf
import wage_phillips as ph
import gold_miners as gm
import dividend_growth as dg

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("buckets NFCI: fronteras -0,5/0/0,5",
      nf.bucket_of(-1) == "Muy flojo (<−0,5)"
      and nf.bucket_of(-0.5) == "Flojo (−0,5 a 0)"
      and nf.bucket_of(0) == "Restrictivo (0 a 0,5)"
      and nf.bucket_of(0.5) == "Muy restrictivo (>0,5)")
check("regímenes Phillips: fronteras 4/5/6 y predicción",
      ph.regime_of(3) == "Paro <4%" and ph.regime_of(4) == "4–5%"
      and ph.regime_of(5) == "5–6%" and ph.regime_of(6) == "Paro >6%"
      and ph.predicted_wage(-0.285, 4.57, 4) == 3.43)
check("beta sintética GDX: activo = 1,8 x GLD",
      gm.beta_to(pd.Series([1.8, -3.6, 5.4, -7.2]),
                 pd.Series([1.0, -2.0, 3.0, -4.0])) == 1.8
      and gm.implied_return(1.809, 10) == 18.09
      and gm.implied_return(1.753, -20) == -35.06)
rets = pd.DataFrame({"SCHD": [10.0, -10.0], "SPY": [0.0, 0.0]})
mix = dg.mix_stats(rets, 50)
check("mezcla sintética 50/50: 1,05x0,95=0,9975, DD -5%",
      mix["multiple"] == 0.997 and mix["max_dd_monthly_pct"] == -5.0
      and dg.mix_stats(rets, 0)["multiple"] == 1.0)
dist = pd.DataFrame({"SCHD_dist": [1.0, 2.0]},
                    index=pd.to_datetime(["2015-06-30", "2025-06-30"]))
check("crecimiento distribución sintético: duplicar en 10a = 7,18%",
      dg.dist_growth(dist, "SCHD") == 7.18)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

n = load("nfci_summary.json")
check("NFCI -0,422 (percentil 47,1; ANFCI -0,455) al 2026-12-04",
      n["current"]["nfci"] == -0.422
      and n["current"]["nfci_percentile"] == 47.1
      and n["current"]["anfci"] == -0.455
      and n["current"]["nfci_max"] == 5.23
      and n["current"]["asof"] == "2026-12-04"
      and n["current"]["months"] == 672)
check("buckets NFCI: recesión +12m 7,2% -> 67,5%, SPY no monótono",
      n["buckets"][0]["recession_next12_share_pct"] == 7.2
      and n["buckets"][3]["recession_next12_share_pct"] == 67.5
      and n["buckets"][2]["spy_fwd12_median_pct"] == -4.96
      and n["buckets"][2]["months_spy"] == 12
      and n["buckets"][3]["months_spy"] == 18
      and sum(b["months_all"] for b in n["buckets"]) == 671
      and n["current"]["corr_nfci_spy_fwd12"] == -0.041)

p = load("phillips_summary.json")
check("paro 4,0%; ECI 3,37% i.a.; AHE 2,97% vs IPC 3,73%",
      p["current"]["unrate_pct"] == 4.0
      and p["current"]["eci_yoy_pct"] == 3.37
      and p["current"]["ahe_yoy_pct"] == 2.97
      and p["current"]["cpi_yoy_pct"] == 3.73
      and p["current"]["real_ahe_yoy_pct"] == -0.76
      and p["current"]["quarters_eci"] == 99)
check("pendiente ECI estable, AHE se rompe tras 2020",
      p["regressions"][0]["slope"] == -0.285
      and p["regressions"][1]["slope"] == -0.222
      and p["regressions"][2]["slope"] == -0.249
      and p["regressions"][4]["slope"] == -0.161
      and p["regressions"][5]["slope"] == 0.188
      and p["regimes"][0]["eci_median_pct"] == 4.1
      and p["regimes"][3]["eci_median_pct"] == 1.98
      and sum(r["quarters_eci"] for r in p["regimes"]) == 99
      and p["scenario_grid"][1]["eci_predicted_pct"] == 3.43)

g = load("goldminers_summary.json")
check("GDX 2,366x CAGR 4,29% vs GLD 5,171x 8,34% desde 2006-05",
      g["current"]["gdx"]["multiple"] == 2.366
      and g["current"]["gdx"]["cagr_pct"] == 4.29
      and g["current"]["gld"]["multiple"] == 5.171
      and g["current"]["gld"]["cagr_pct"] == 8.34
      and g["current"]["months"] == 246
      and g["current"]["start"] == "2006-05-22")
check("beta GDX 1,809 (rodante 1,753); ratio 0,457 relDD -79,1%",
      g["current"]["beta_gld"] == 1.809
      and g["current"]["beta_roll36"] == 1.753
      and g["current"]["beta_gc"] == 1.822
      and g["current"]["ratio_end"] == 0.457
      and g["current"]["ratio_rel_dd_pct"] == -79.1
      and g["current"]["capture_down_median_pct"] == -6.84
      and g["eras"][3]["gdx_pct"] == 152.3
      and g["scenario_grid"][-1]["gdx_implied_beta_pct"] == 36.18)

d = load("divgrowth_summary.json")
check("SCHD 6,703x CAGR 13,44% vs SPY 7,583x 14,38% desde 2011-10",
      d["current"]["schd"]["multiple"] == 6.703
      and d["current"]["schd"]["cagr_pct"] == 13.44
      and d["current"]["spy"]["multiple"] == 7.583
      and d["current"]["spy"]["cagr_pct"] == 14.38
      and d["current"]["months"] == 181
      and d["current"]["start"] == "2011-10-20")
check("beta rodante SCHD 0,45 mínimo; yield 3,11% vs 1,08%",
      d["current"]["beta_spy"] == 0.818
      and d["current"]["beta_roll36"] == 0.45
      and d["current"]["beta_roll36_min"] == 0.45
      and d["current"]["schd_dist_yield_pct"] == 3.11
      and d["current"]["spy_dist_yield_pct"] == 1.08
      and d["current"]["schd_dist_growth_pct"] == 10.6
      and d["current"]["excess36_win_pct"] == 24.0
      and d["eras"][1]["schd_pct"] == 47.1
      and d["scenario_grid"][2]["cagr_pct"] == 14.0
      and d["scenario_grid"][2]["max_dd_monthly_pct"] == -20.5)

# notebooks ola 19
for nb_name in ("condiciones_y_phillips.ipynb",
                "mineras_y_schd.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 19: todo OK")
sys.exit(1 if FAIL else 0)
