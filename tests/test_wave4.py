#!/usr/bin/env python3
"""Tests ola 4: vol targeting (sin look-ahead), griegas, concentración.
Uso: python tests/test_wave4.py"""
import json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "risk"))
import vol_targeting as vt
import options_greeks as og
import concentration as cn

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- vol targeting: peso usa solo pasado ---
rng = np.random.default_rng(7)
idx = pd.bdate_range("2020-01-01", periods=300)
prices = pd.Series(100 * np.cumprod(1 + rng.normal(0.0004, 0.02, 300)), index=idx)
w1 = vt.weights(prices, 0.15)
shocked = prices.copy(); shocked.iloc[-1] *= 1.5  # shock hoy
w2 = vt.weights(shocked, 0.15)
check("peso de hoy no cambia con el precio de hoy (sin look-ahead)",
      abs(w1.iloc[-1] - w2.iloc[-1]) < 1e-12)
check("pesos en [0,1]", bool(((w1.dropna() >= 0) & (w1.dropna() <= 1)).all()))
# vol constante conocida: retornos alternos +-1% -> RV aprox 0.01*sqrt(252)*sqrt(21/20)
alt = pd.Series(100 * np.cumprod(1 + np.where(np.arange(200) % 2, 0.01, -0.01)),
                index=pd.bdate_range("2020-01-01", periods=200))
rv = vt.realised_vol(alt).dropna().iloc[-1]
check("RV de serie alterna +-1% ≈ 16.3%", abs(rv - 0.163) < 0.01)
r = vt.run(prices, 0.15)
check("run: múltiplo y DD finitos", math.isfinite(r["final_multiple"])
      and -100 < r["max_drawdown_pct"] <= 0)
check("run: vol realizada cerca del objetivo (10-20% para objetivo 15)",
      0.08 < r["vol_pct"] / 100 < 0.22)
bh = vt.run(prices, None)
check("buy&hold y VT arrancan el mismo día", bh["start"] == r["start"])

# --- datos reales publicados ---
summ = json.loads((ROOT / "outputs/voltarget_summary.json").read_text())
check("corte voltarget 2026-12-11", summ["meta"]["cutoff"] == "2026-12-11")
spy = {x["target_vol_pct"]: x for x in summ["assets"]["SPY"]["rows"]}
sox = {x["target_vol_pct"]: x for x in summ["assets"]["SOXL"]["rows"]}
check("SPY VT15: DD menor y múltiplo menor que B&H",
      spy[15.0]["max_drawdown_pct"] > spy[None]["max_drawdown_pct"]
      and spy[15.0]["final_multiple"] < spy[None]["final_multiple"])
check("SOXL VT50: DD menor que B&H (-90.5)",
      sox[50.0]["max_drawdown_pct"] > sox[None]["max_drawdown_pct"])
check("vol realizada crece con el objetivo (ambos activos)",
      spy[10.0]["vol_pct"] < spy[15.0]["vol_pct"] < spy[20.0]["vol_pct"]
      and sox[30.0]["vol_pct"] < sox[50.0]["vol_pct"] < sox[70.0]["vol_pct"])

# --- griegas: paridad, límites, signos ---
c = og.black_scholes(100, 100, 90/365, 0.30, 0.04, "call")
p = og.black_scholes(100, 100, 90/365, 0.30, 0.04, "put")
parity = 100 - 100 * math.exp(-0.04 * 90/365)
check("paridad put-call", abs((c["price"] - p["price"]) - parity) < 1e-9)
check("delta call en (0,1), put en (-1,0), suma 1",
      0 < c["delta"] < 1 and -1 < p["delta"] < 0
      and abs(c["delta"] - p["delta"] - 1) < 1e-9)
check("gamma/vega iguales call y put, theta<0",
      abs(c["gamma"] - p["gamma"]) < 1e-12
      and abs(c["vega_per_pp"] - p["vega_per_pp"]) < 1e-12
      and c["theta_per_day"] < 0 and p["theta_per_day"] < 0)
deep_itm = og.black_scholes(200, 100, 30/365, 0.20, 0.04, "call")
check("call deep ITM delta≈1", deep_itm["delta"] > 0.999)
expiry = og.black_scholes(110, 100, 0, 0.30, 0.04, "call")
check("al vencimiento precio=intrínseco", expiry["price"] == 10.0)
# delta numérica vs analítica
h = 0.01
num_delta = (og.black_scholes(100+h, 100, 0.25, 0.3, 0.04, "call")["price"]
             - og.black_scholes(100-h, 100, 0.25, 0.3, 0.04, "call")["price"]) / (2*h)
ana = og.black_scholes(100, 100, 0.25, 0.3, 0.04, "call")["delta"]
check("delta analítica == numérica", abs(num_delta - ana) < 1e-4)

# --- concentración ---
eq = cn.concentration([1]*6)
check("equiponderada 6: HHI=1/6, efectivas=6",
      abs(eq["hhi"] - 1/6) < 1e-12 and abs(eq["effective_n"] - 6) < 1e-9)
one = cn.concentration([100])
check("una posición: HHI=1, efectivas=1", one["hhi"] == 1 and one["effective_n"] == 1)
preset = cn.concentration([40, 25, 15, 10, 6, 4])
check("preset HHI=0.2602, efectivas≈3.84",
      abs(preset["hhi"] - 0.2602) < 1e-9 and abs(preset["effective_n"] - 3.843) < 0.001)
check("escala invariante", abs(cn.concentration([4, 2.5, 1.5, 1, .6, .4])["hhi"]
                               - preset["hhi"]) < 1e-12)
try:
    cn.concentration([0, 0]); check("pesos cero rechazados", False)
except ValueError:
    check("pesos cero rechazados", True)

print(f"\n{len(FAIL)} fallos" if FAIL else "\nTests ola 4: todo OK")
sys.exit(1 if FAIL else 0)
