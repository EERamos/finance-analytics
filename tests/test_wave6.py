#!/usr/bin/env python3
"""Tests ola 6: dividendos/recompra, oro/BTC, FOMC, TLH, reproducibilidad.
Uso: .venv/bin/python tests/test_wave6.py"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "strategies"))
sys.path.insert(0, str(ROOT / "risk"))
sys.path.insert(0, str(ROOT / "macro"))
from common.finance_stats import equity_stats, rolling_win_rate
import gold_bitcoin_diversification as gb
import fomc_event_study as fomc
import tax_loss_harvesting as tlh

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético: stats y rebalanceo ---
idx = pd.bdate_range("2020-01-01", periods=505)
flat = pd.Series(1.0, index=idx)
check("equity plana: múltiplo 1, DD 0",
      equity_stats(flat)["final_multiple"] == 1.0
      and equity_stats(flat)["max_dd_pct"] == 0.0)
up = pd.Series(np.linspace(1, 2, len(idx)), index=idx)
check("rolling win: la que sube gana siempre",
      rolling_win_rate(up, flat, 1)["win_pct"] == 100.0)
px = pd.DataFrame({"SPY": 100 * 1.001 ** np.arange(len(idx)),
                   "GLD": 50.0}, index=idx)
eq_free, _ = gb.rebalance(px, {"SPY": .9, "GLD": .1}, cost_bp=0)
eq_cost, turn = gb.rebalance(px, {"SPY": .9, "GLD": .1}, cost_bp=100)
check("rebalanceo: coste reduce equity y turnover > 0",
      eq_cost.iloc[-1] < eq_free.iloc[-1] and turn > 0)
eq_spy, turn_spy = gb.rebalance(px, {"SPY": 1.0})
check("100% un activo: turnover 0 y sigue al activo",
      turn_spy == 0.0 and abs(eq_spy.iloc[-1] - px["SPY"].iloc[-1] / 100) < 1e-9)

# --- sintético FOMC: matriz de eventos ---
rets = pd.Series(0.0, index=pd.bdate_range("2021-01-01", periods=60))
event_day = str(rets.index[30].date())
rets.iloc[30] = 0.02; rets.iloc[29] = 0.01
mat = fomc.event_matrix(rets, [event_day, "1999-01-01"])
check("matriz FOMC: offset 0 y -1 correctos, fecha ausente fuera",
      len(mat) == 1 and mat.iloc[0][0] == 0.02 and mat.iloc[0][-1] == 0.01)
check("fechas FOMC: 48 programadas 2021-2026, ordenadas, 8/año",
      len(fomc.FOMC_DATES) == 48 and fomc.FOMC_DATES == sorted(fomc.FOMC_DATES)
      and all(sum(d.startswith(str(y)) for d in fomc.FOMC_DATES) == 8
              for y in range(2021, 2027)))

# --- sintético TLH ---
r = tlh.harvest(20000, 15000, 20)
check("TLH base: ahorro 3600, arrastre 2000, neto mismo tipo 0",
      r["saving_now"] == 3600 and r["carried_forward"] == 2000
      and r["net_if_same_rate"] == 0)
r2 = tlh.harvest(5000, 0, 20)
check("TLH sin ganancia: solo límite ordinario",
      r2["offset_ordinary"] == 3000 and r2["saving_now"] == 600)
r3 = tlh.harvest(10000, 10000, 30, future_rate_pct=15)
check("TLH tipo futuro menor: neto positivo",
      r3["saving_now"] == 3000 and r3["future_cost_if_recovers"] == 1500)
check("TLH pérdida cero: todo cero",
      tlh.harvest(0, 50000, 20)["saving_now"] == 0)

# --- datos reales publicados ---
div = json.loads((ROOT / "outputs/dividend_summary.json").read_text())
rows = {r["ticker"]: r for r in div["rows"]}
check("dividendos: corte y periodo común coherentes",
      div["meta"]["cutoff"] == "2026-12-11"
      and div["meta"]["common_start"] == rows["NOBL"]["start"])
check("dividendos: SPY bate a NOBL y PKW en CAGR (publicado)",
      rows["SPY"]["cagr_pct"] > rows["PKW"]["cagr_pct"] > rows["NOBL"]["cagr_pct"])
check("dividendos: ventanas COVID negativas para todos",
      all(div["windows"][0][t] < 0 for t in ("NOBL", "PKW", "SCHD", "SPY")))

gbd = json.loads((ROOT / "outputs/goldbtc_summary.json").read_text())
grows = {r["key"]: r for r in gbd["rows"]}
check("oro/BTC: rejilla BTC monótona en múltiplo",
      all(a["final_multiple"] < b["final_multiple"]
          for a, b in zip(gbd["btc_grid"], gbd["btc_grid"][1:])))
check("oro/BTC: oro recorta vol y DD vs SPY (común y largo)",
      grows["gold10"]["vol_pct"] < grows["spy100"]["vol_pct"]
      and gbd["gold_long"][2]["max_dd_pct"] > gbd["gold_long"][0]["max_dd_pct"])
check("oro/BTC: BTC solo DD < -70% (aviso de régimen con dato)",
      gbd["solo"]["BTC-USD"]["max_dd_pct"] < -70)

f = json.loads((ROOT / "outputs/fomc_summary.json").read_text())
check("FOMC: 47 eventos con ventana completa (dic-2026 fuera)",
      f["meta"]["events"] == 47 and f["meta"]["last_event"] == "2026-10-28")
check("FOMC: ningún offset |t| >= 2 (sin deriva significativa)",
      all(abs(r["t_stat"]) < 2 for r in f["by_offset"]))
check("FOMC: día FOMC más volátil que día normal",
      f["by_offset"][5]["std_pct"] > f["non_fomc"]["std_pct"])

# --- reproducibilidad ---
check("requirements.txt fija las 4 dependencias usadas",
      all(f"{pkg}==" in (ROOT / "requirements.txt").read_text()
          for pkg in ("pandas", "numpy", "matplotlib", "yfinance")))
check("Makefile con setup/data/test/audit",
      all(t in (ROOT / "Makefile").read_text()
          for t in ("setup:", "data:", "test:", "audit:")))
check("DATA_DICTIONARY y notebooks presentes",
      (ROOT / "DATA_DICTIONARY.md").exists()
      and (ROOT / "notebooks/README.md").exists()
      and json.loads((ROOT / "notebooks/explorar_outputs.ipynb").read_text())["nbformat"] == 4)
html = (ROOT / "docs/index.html").read_text()
check("HTML: secciones XX-XXIII y riesgos XXIV",
      all(f'id="{i}"' in html for i in ("dividendos", "oro-bitcoin", "fomc", "tlh"))
      and "XXIV." in html)

print(f"\n{len(FAIL)} fallos" if FAIL else "\nTodo OK")
sys.exit(1 if FAIL else 0)
