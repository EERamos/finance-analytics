#!/usr/bin/env python3
"""Tests ola 11: recesión/Sahm, vivienda, sentimiento, margen FINRA.
Uso: .venv/bin/python tests/test_wave11.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk"):
    sys.path.insert(0, str(ROOT / d))
import recession_indicators as rec
import housing_starts as hou
import consumer_sentiment as sen
import margin_debt as mar
from common.fred_wave11 import parse_finra_xlsx

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("Sahm escenario: paro=base -> 0; +0,5 -> umbral",
      rec.sahm_scenario(4.133, 4.133) == 0
      and abs(rec.sahm_scenario(4.633, 4.133) - 0.5) < 1e-9)
check("cuota hipoteca: 0% = principal/360; crece con el tipo",
      abs(hou.monthly_payment(100_000, 0) - 100_000 / 360) < 1e-9
      and hou.monthly_payment(100_000, 7) > hou.monthly_payment(100_000, 3)
      and abs(hou.monthly_payment(100_000, 6) - 599.55) < 0.01)
check("régimen sentimiento: fronteras 60/80/100",
      sen.regime_of(59.9).startswith("Muy bajo")
      and sen.regime_of(60).startswith("Bajo")
      and sen.regime_of(80).startswith("Normal")
      and sen.regime_of(100).startswith("Alto"))
check("régimen margen: fronteras 0/20",
      mar.regime_of(-0.1).endswith("<0%")
      and mar.regime_of(0).endswith("0–20%")
      and mar.regime_of(20).endswith("≥20%"))
check("nivel implícito margen: -20% de 1000 = 800",
      mar.implied_level_bn(1000, -20) == 800
      and mar.implied_level_bn(1000, 0) == 1000)
idx = pd.date_range("2020-01-31", periods=8, freq="ME")
eps = rec.sahm_episodes(
    pd.Series([0.1, 0.6, 0.7, 0.2, 0.1, 0.55, 0.1, 0.1], index=idx),
    pd.Series([0, 1, 1, 0, 0, 0, 0, 0], index=idx))
check("episodios Sahm sintéticos: 2, uno con recesión",
      len(eps) == 2 and eps[0]["recession_within_6m"]
      and eps[0]["months"] == 2)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

r = load("recession_summary.json")
check("paro 4,0% y Sahm -0,03 al 2026-11, sin recesión NBER",
      r["current"]["unrate_pct"] == 4.0
      and r["current"]["sahm_pp"] == -0.03
      and r["current"]["asof_month"] == "2026-11-30"
      and not r["current"]["in_recession_nber"])
check("Sahm: 14 episodios, 12 con recesión, falsas 1976 y 2024",
      r["stats"]["sahm_episodes"] == 14
      and r["stats"]["sahm_episodes_with_recession"] == 12
      and [e["start"][:4] for e in r["episodes"]
           if not e["recession_within_6m"]] == ["1976", "2024"])
check("claims 4s en percentil bajo; nóminas enfriándose",
      r["current"]["claims_4w_percentile"] < 5
      and r["current"]["payroll_chg_3m_avg_k"]
      < r["current"]["payroll_chg_12m_avg_k"])
check("escenario Sahm monótono y cruza umbral entre 4,5 y 5,0",
      all(a["sahm_pp"] < b["sahm_pp"] for a, b in
          zip(r["scenario_grid"], r["scenario_grid"][1:]))
      and not r["scenario_grid"][3]["trigger"]
      and r["scenario_grid"][4]["trigger"])

h = load("housing_summary.json")
check("inicios 1309k / permisos 1297k al 2026-10, hipoteca 7,23%",
      h["current"]["starts_k_saar"] == 1309
      and h["current"]["permits_k_saar"] == 1297
      and h["current"]["mortgage30_pct"] == 7.23)
check("máximo de inicios 1972 (no 2006); valle 2009",
      h["current"]["starts_peak_date"].startswith("1972")
      and h["current"]["starts_trough_date"].startswith("2009")
      and h["current"]["starts_vs_peak_pct"] < -40)
check("permisos correlacionan con inicios; tipo frena inicios",
      h["stats"]["lead_corr_yoy"]["lag_0m"] > 0.85
      and h["stats"]["corr_starts_yoy_vs_mortgage_chg12"] < -0.3)
check("rejilla cuota creciente en el tipo",
      all(a["payment_per_100k"] < b["payment_per_100k"] for a, b in
          zip(h["scenario_grid"], h["scenario_grid"][1:])))

s = load("sentiment_summary.json")
check("Michigan 48,0 al 2026-10, percentil <1, racha <60 larga",
      s["current"]["level"] == 48.0
      and s["current"]["percentile_since_1978"] < 1
      and s["current"]["months_below_60_streak"] >= 12)
check("forward contrarian: <60 mediano > >100 mediano",
      s["forward_12m_by_regime"][0]["spy_fwd_median_pct"]
      > s["forward_12m_by_regime"][3]["spy_fwd_median_pct"]
      and s["forward_12m_by_regime"][0]["months"] < 40)
check("sentimiento apenas correlaciona con paro",
      abs(s["stats"]["corr_vs_unrate"]) < 0.4)

m = load("margin_summary.json")
check("margen $1.360,7 mil M al 2026-11, -9,4% vs máximo 2026-06",
      m["current"]["debit_bn_usd"] == 1360.7
      and m["current"]["peak_date"] == "2026-06-30"
      and m["current"]["vs_peak_pct"] == -9.4
      and m["current"]["months"] == 359)
check("margen i.a. correlaciona con SPY i.a. (>0,7)",
      m["stats"]["corr_yoy_vs_spy_yoy"] > 0.7)
check("forward: margen ≥20% i.a. peor que margen cayendo",
      m["forward_12m_by_yoy"][2]["spy_fwd_median_pct"]
      < m["forward_12m_by_yoy"][0]["spy_fwd_median_pct"])
check("escenario margen: -20% reproduce nivel implícito",
      abs(m["scenario_grid"][2]["implied_bn_usd"]
          - m["current"]["debit_bn_usd"] * 0.8) < 0.2)

# notebooks ola 11
for nb_name in ("recesion_y_vivienda.ipynb",
                "sentimiento_y_margen.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 11: todo OK")
sys.exit(1 if FAIL else 0)
