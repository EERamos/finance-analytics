#!/usr/bin/env python3
"""Tests ola 8: estacionalidad, REIT/commodities, convertibles/
preferentes, TIPS/breakeven. Uso: .venv/bin/python tests/test_wave8.py"""
import json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk"):
    sys.path.insert(0, str(ROOT / d))
import seasonality as sea
import reit_commodity as rei
import convertible_preferred as con
import tips_breakeven as tip
from common.finance_stats import rebalance_annual

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético: t / Welch ---
x = pd.Series([0.01] * 100)
check("t de serie constante es nan (sd=0)", math.isnan(sea.t_stat(x)))
rng = np.random.default_rng(8)
a = pd.Series(rng.normal(0.02, 0.01, 500))
b = pd.Series(rng.normal(0.00, 0.01, 500))
check("Welch detecta diferencia clara", sea.welch_t(a, b) > 10)
check("Welch misma muestra = 0", abs(sea.welch_t(a, a)) < 1e-12)

# --- sintético: estrategia estacional ---
idx = pd.bdate_range("2020-01-01", "2021-12-31")
spy = pd.Series(100 * 1.001 ** np.arange(len(idx)), index=idx)
eq_w = sea.seasonal_strategy(spy, {11, 12, 1, 2, 3, 4}, cost_bp=0)
eq_s = sea.seasonal_strategy(spy, {5, 6, 7, 8, 9, 10}, cost_bp=0)
eq_bh = spy / spy.iloc[0]
check("nov-abr + may-oct (sin coste) ≈ buy & hold en log",
      abs(math.log(eq_w.iloc[-1]) + math.log(eq_s.iloc[-1])
          - math.log(eq_bh.iloc[-1])) < 0.01)
eq_cost = sea.seasonal_strategy(spy, {11, 12, 1, 2, 3, 4}, cost_bp=10)
check("coste por cambio reduce la equity estacional",
      eq_cost.iloc[-1] < eq_w.iloc[-1])

# --- sintético: rebalanceo anual compartido ---
px = pd.DataFrame({"A": 100 * 1.002 ** np.arange(600), "B": [100.0] * 600},
                  index=pd.bdate_range("2020-01-01", periods=600))
eq, turn = rebalance_annual(px, {"A": 0.5, "B": 0.5}, cost_bp=0)
eq_free = 0.5 * px["A"].iloc[-1] / 100 + 0.5
check("rebalanceo: entre B&H de patas y con turnover > 0",
      1 < eq.iloc[-1] and turn > 0)
eq_flat, turn_flat = rebalance_annual(
    pd.DataFrame({"A": [100.0] * 600, "B": [50.0] * 600}, index=px.index),
    {"A": 0.5, "B": 0.5})
check("rebalanceo plano: equity 1 y turnover 0",
      abs(eq_flat.iloc[-1] - 1) < 1e-12 and turn_flat == 0)

# --- sintético: captura y breakeven ---
monthly = pd.DataFrame({"SPY": [0.10, -0.10, 0.02, -0.02],
                        "X": [0.05, -0.03, 0.01, -0.01]})
cap = con.capture(monthly, "X")
check("captura alcista 50% / bajista 33%",
      cap["up_capture_pct"] == 50.0
      and abs(cap["down_capture_pct"] - 33.3) < 0.1)
check("breakeven Fisher exacto < diferencia simple si real > 0",
      tip.breakeven_exact(4.93, 2.80) < 4.93 - 2.80
      and abs(tip.breakeven_exact(4.93, 2.80) - 2.072) < 0.001)
grid = tip.scenario_grid(2.13)
check("rejilla de escenario: exceso 0 en el breakeven (interp.)",
      grid[0]["excess_pp_per_year"] == -2.13
      and all(g2["excess_pp_per_year"] > g1["excess_pp_per_year"]
              for g1, g2 in zip(grid, grid[1:])))

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("seasonality_summary.json")
check("estacionalidad: corte 2026-12-11, 406 meses, 12 filas",
      s["meta"]["cutoff"] == "2026-12-11" and s["meta"]["months"] == 406
      and len(s["by_month"]) == 12
      and sum(m["n"] for m in s["by_month"]) == 406)
check("sell in May: diferencia positiva pero t no significativo",
      s["halves"]["diff_mean_pp"] > 0 and abs(s["halves"]["welch_t"]) < 2)
check("solo nov-abr < buy & hold en múltiplo, DD menor",
      s["strategies"][1]["final_multiple"] < s["strategies"][0]["final_multiple"]
      and s["strategies"][1]["max_dd_pct"] > s["strategies"][0]["max_dd_pct"])
check("noviembre mejor mes medio, septiembre peor",
      s["best_month"]["month"] == 11 and s["worst_month"]["month"] == 9)
check("día de semana: 5 filas, n suma sesiones-1",
      len(s["by_dow"]) == 5
      and sum(d["n"] for d in s["by_dow"]) == s["meta"]["sessions"] - 1)

r = load("reitcommodity_summary.json")
check("REIT/commodities: común desde DBC 2006, 5 carteras",
      r["meta"]["common_start"] == "2006-02-06" and len(r["rows"]) == 5)
rows = {x["key"]: x for x in r["rows"]}
check("ni VNQ ni DBC mejoran el Sharpe del 60/40 en el común",
      rows["reit10"]["sharpe"] < rows["base6040"]["sharpe"]
      and rows["dbc10"]["sharpe"] < rows["base6040"]["sharpe"])
solo = {x["ticker"]: x for x in r["solo"]}
check("VNQ beta > 1 y DD peor que SPY; DBC CAGR < 3%",
      solo["VNQ"]["beta_vs_spy"] > 1
      and solo["VNQ"]["max_dd_pct"] < solo["SPY"]["max_dd_pct"]
      and solo["DBC"]["cagr_pct"] < 3)
check("rejillas DBC/VNQ 0-20% en pasos de 2 (11 filas)",
      len(r["grid_dbc"]) == 11 and len(r["grid_vnq"]) == 11
      and r["grid_dbc"][0]["cagr_pct"] == rows["base6040"]["cagr_pct"])

c = load("convertible_summary.json")
check("convertibles: común desde CWB 2009 (sin valle GFC, declarado)",
      c["meta"]["common_start"] == "2009-04-16"
      and "GFC" in c["meta"]["note"])
csolo = {x["ticker"]: x for x in c["solo"]}
check("CWB CAGR > PFF > AGG; captura CWB casi simétrica",
      csolo["CWB"]["cagr_pct"] > csolo["PFF"]["cagr_pct"]
      > csolo["AGG"]["cagr_pct"]
      and abs(csolo["CWB"]["up_capture_pct"]
              - csolo["CWB"]["down_capture_pct"]) < 5)
check("bloque largo incluye GFC: PFF cayó más que HYG",
      c["long_windows"][0]["PFF"] < c["long_windows"][0]["HYG"] < 0
      and c["long_windows"][0]["AGG"] > 0)
check("rejilla CWB 0-40% monótona en vol",
      len(c["grid_cwb"]) == 9
      and all(a["vol_pct"] <= b["vol_pct"]
              for a, b in zip(c["grid_cwb"], c["grid_cwb"][1:])))

t = load("tips_summary.json")
cur = t["current"]
check("TIPS: nominal - real = breakeven (identidad FRED)",
      abs(cur["nominal10_pct"] - cur["real10_pct"]
          - cur["breakeven10_pct"]) < 0.011
      and t["meta"]["identity_max_err_pp"] < 0.011)
check("TIPS: real 10a en percentil alto, breakeven plausible",
      t["stats"]["DFII10"]["percentile"] > 90
      and 0 < cur["breakeven10_pct"] < 4)
rvb = t["realized_vs_breakeven"]
check("realizada vs breakeven: MAE > |error medio|, meses > 100",
      rvb["mae_pp"] > abs(rvb["mean_error_pp"]) and rvb["months"] > 100)
tsolo = {x["ticker"]: x for x in t["solo"]}
check("TIP DD menor que IEF; ventana inflación TIP > IEF",
      tsolo["TIP"]["max_dd_pct"] > tsolo["IEF"]["max_dd_pct"]
      and t["windows"][2]["TIP"] > t["windows"][2]["IEF"])

# notebooks ola 8
for nb_name in ("estacionalidad_y_diversificadores.ipynb",
                "hibridos_y_tips.ipynb"):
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
    except Exception as e:  # noqa: BLE001
        ok = False
        print("  error notebook:", e)
    check(f"notebook {nb_name}: celdas ejecutan contra outputs/", ok)

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 8: todo OK")
sys.exit(1 if FAIL else 0)
