#!/usr/bin/env python3
"""Tests ola 5: momentum sectorial, curva, peso/dólar, retiro MC.
Uso: python tests/test_wave5.py"""
import json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "strategies"))
sys.path.insert(0, str(ROOT / "macro"))
sys.path.insert(0, str(ROOT / "risk"))
import sector_momentum as sm
import yield_curve as yc
import mxn_decomposition as mx
import withdrawal_mc as wd

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- momentum sintético: señal 12-1 y sin look-ahead ---
idx = pd.date_range("2020-01-31", periods=30, freq="ME")
# A sube 2%/mes siempre; B plano; C baja; D/E/F planos (universo >=5)
m = pd.DataFrame({
    "A": 100 * 1.02 ** np.arange(30), "B": 100.0,
    "C": 100 * 0.99 ** np.arange(30), "D": 100.0, "E": 100.0, "F": 100.0,
}, index=idx)
sig = sm.signal(m, 12, 1)
check("señal 12-1 de A = 1.02^11-1 (salta el último mes)",
      abs(sig["A"].iloc[-1] - (1.02 ** 11 - 1)) < 1e-9)
shocked = m.copy(); shocked.iloc[-1] *= 3  # shock en el último mes
check("señal de hoy no usa el precio de hoy (skip=1)",
      abs(sm.signal(shocked, 12, 1)["A"].iloc[-1] - sig["A"].iloc[-1]) < 1e-12)
r0 = sm.run(m, sig, 1, cost_bp=0)
check("top1 sintético elige A y gana ~2%/mes",
      all(h == ["A"] for h in r0["holdings"])
      and abs(r0["rets"].mean() - 0.02) < 1e-9)
r_cost = sm.run(m, sig, 3, cost_bp=50)
r_free = sm.run(m, sig, 3, cost_bp=0)
check("coste reduce equity (turnover>0 al rotar empates)",
      r_cost["equity"].iloc[-1] <= r_free["equity"].iloc[-1])

# --- curva sintética: episodios ---
s = pd.Series([0.5, -0.1, -0.2, -0.3, 0.1, -0.5, 0.2],
              index=pd.bdate_range("2020-01-01", periods=7))
eps = yc.episodes(s, min_sessions=2)
check("episodios sintéticos: 1 de 3 sesiones, flicker excluido",
      len(eps) == 1 and eps[0]["sessions"] == 3
      and eps[0]["min_spread_pp"] == -0.3)

# --- MXN sintético: identidad multiplicativa exacta ---
spy = pd.Series([100.0, 80.0], index=pd.to_datetime(["2020-01-01", "2020-12-31"]))
fx = pd.Series([20.0, 25.0], index=spy.index)
b = mx.block(spy, fx)
check("identidad MXN: -20% USD × +25% FX = 0% MXN",
      b["spy_usd_pct"] == -20.0 and b["fx_pct"] == 25.0
      and abs(b["spy_mxn_pct"]) < 0.05)

# --- retiro MC: determinista con sigma=0 y PRNG estable ---
det = wd.simulate(0.05, 0.0, 0.04, 30)
check("sigma=0, mu 5%, retiro 4%: éxito 100%",
      det["success_pct"] == 100.0 and det["median_final"] > 0)
ruin = wd.simulate(0.0, 0.0, 0.05, 30)
check("mu=0, retiro 5% x30: ruina segura", ruin["success_pct"] == 0.0)
rng = wd.Mulberry32(20261213)
first = [round(rng.random(), 10) for _ in range(3)]
check("mulberry32 semilla fija reproducible",
      first == [round(x, 10) for x in
                [wd.Mulberry32(20261213).random()]] + first[1:] and
      all(0 <= x < 1 for x in first))
base = wd.simulate(0.05, 0.15, 0.04, 30)
check("base MC reproducible (misma semilla, mismo éxito)",
      base["success_pct"] == wd.simulate(0.05, 0.15, 0.04, 30)["success_pct"])

# --- datos reales publicados ---
mom = json.loads((ROOT / "outputs/momentum_summary.json").read_text())
rows = {r["key"]: r for r in mom["rows"]}
check("momentum corte 2026-12-11 y 324 meses",
      mom["meta"]["cutoff"] == "2026-12-11" and rows["momentum_top3"]["months"] == 324)
check("equiponderado bate a momentum tras costes (titular honesto)",
      rows["equal_weight"]["cagr_pct"] > rows["momentum_top3"]["cagr_pct"]
      > rows["spy"]["cagr_pct"])
check("turnover momentum >> equiponderado",
      rows["momentum_top3"]["turnover_per_year"] > 5
      and rows["equal_weight"]["turnover_per_year"] < 1)
costs = [c["cagr_pct"] for c in mom["cost_grid"]]
check("CAGR decrece con el coste", costs == sorted(costs, reverse=True))
check("rejilla fragilidad completa 3x4", len(mom["fragility"]) == 12)
check("ranking actual: 11 sectores ordenados desc",
      len(mom["current_ranking"]) == 11 and
      [c["signal_12_1_pct"] for c in mom["current_ranking"]] ==
      sorted((c["signal_12_1_pct"] for c in mom["current_ranking"]), reverse=True))

yld = json.loads((ROOT / "outputs/yield_summary.json").read_text())
check("curva: spread actual = 10a-3m de la foto",
      abs(yld["meta"]["current_spread_pp"] -
          (yld["meta"]["latest_yields"]["10 años"] -
           yld["meta"]["latest_yields"]["3 meses"])) < 0.02)
check("episodios ordenados y >=20 sesiones",
      all(e["sessions"] >= 20 for e in yld["episodes"]) and
      [e["start"] for e in yld["episodes"]] ==
      sorted(e["start"] for e in yld["episodes"]))
check("episodio más largo 2022-2024, 503 sesiones",
      yld["meta"]["longest_episode"]["start"] == "2022-11-10"
      and yld["meta"]["longest_episode"]["sessions"] == 503)
check("forward n=3 con signos mixtos a 24m",
      len(yld["forward_after_inversion"]) == 3 and
      any(r["spy_fwd_24m_pct"] < 0 for r in yld["forward_after_inversion"]) and
      any(r["spy_fwd_24m_pct"] > 0 for r in yld["forward_after_inversion"]))

mxn = json.loads((ROOT / "outputs/mxn_summary.json").read_text())
mm = mxn["meta"]
check("CAGR MXN ≈ (1+USD)(1+FX)-1",
      abs(mm["cagr_mxn_pct"] -
          100 * ((1 + mm["cagr_usd_pct"] / 100) * (1 + mm["cagr_fx_pct"] / 100) - 1)) < 0.05)
check("correlación activo-divisa negativa y DD MXN menor",
      mm["corr_daily_asset_fx"] < -0.2
      and mm["max_dd_mxn_pct"] > mm["max_dd_usd_pct"])
for w in mxn["windows"] + mxn["annual"]:
    ident = 100 * ((1 + w["spy_usd_pct"] / 100) * (1 + w["fx_pct"] / 100) - 1)
    if abs(ident - w["spy_mxn_pct"]) > 0.35:  # redondeo a 1 decimal
        check(f"identidad anual/ventana {w.get('year', w.get('label'))}", False)
        break
else:
    check("identidad multiplicativa en todas las filas anuales/ventanas", True)
check("2022: peso apreció y empeoró (fx<0, mxn<usd)",
      mxn["windows"][2]["fx_pct"] < 0
      and mxn["windows"][2]["spy_mxn_pct"] < mxn["windows"][2]["spy_usd_pct"])

wds = json.loads((ROOT / "outputs/withdrawal_summary.json").read_text())
grid = [g["success_pct"] for g in wds["withdrawal_grid"]]
check("éxito decrece con la tasa de retiro", grid == sorted(grid, reverse=True))
check("base publicada == simulate() en vivo",
      wds["base"]["success_pct"] == base["success_pct"]
      and abs(wds["base"]["median_final"] - base["median_final"]) < 0.05)
check("abanico: p10<=p50<=p90 cada año",
      all(wds["base_fan"]["p10"][i] <= wds["base_fan"]["p50"][i] <=
          wds["base_fan"]["p90"][i] for i in range(31)))

print(f"\n{len(FAIL)} fallos" if FAIL else "\nTests ola 5: todo OK")
sys.exit(1 if FAIL else 0)
