#!/usr/bin/env python3
"""Tests ola 7: factores, escalera/prima realizada, Fed model, secuencia.
Uso: .venv/bin/python tests/test_wave7.py"""
import json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "valuation", "risk"):
    sys.path.insert(0, str(ROOT / d))
import factor_proxies as fac
import bond_ladder as lad
import fed_model as fed
import sequence_glidepath as gli

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético: beta/alfa ---
rng = np.random.default_rng(7)
idx = pd.bdate_range("2020-01-01", periods=1000)
spy_r = rng.normal(0.0004, 0.01, len(idx))
rets = pd.DataFrame({"SPY": spy_r, "X": 0.0002 + 1.5 * spy_r}, index=idx)
ba = fac.beta_alpha(rets, "X")
check("beta sintética 1.5 y alfa ~5.04%/año",
      abs(ba["beta_vs_spy"] - 1.5) < 1e-6 and abs(ba["alpha_ann_pct"] - 5.04) < 0.01)

# --- sintético: bonos ---
check("bono par: precio = nominal a su rendimiento",
      abs(lad.bond_price(100, 0.05, 10, 0.05) - 100) < 1e-9)
check("subir tipos baja el precio; bajarlos lo sube",
      lad.bond_price(100, 0.05, 10, 0.06) < 100 < lad.bond_price(100, 0.05, 10, 0.04))
check("duración: cupón cero 0.25; par 10a entre 7 y 9",
      lad.macaulay(100, 0.05, 0.25, 0.05) == 0.25
      and 7 < lad.macaulay(100, 0.05, 10, 0.05) < 9)
y = {"^IRX": 4.0, "^FVX": 4.0, "^TNX": 4.0, "^TYX": 4.0}
base = lad.ladder(y, 0.0)
check("escalera a la par vale el capital e ingreso 4%",
      abs(base["ladder_value"] - 100000) < 0.01
      and abs(base["income_per_year"] - 4000) < 0.01)
check("convexidad: +1pp pierde menos que lo que gana −1pp",
      (lad.ladder(y, -1)["ladder_value"] - 100000)
      > (100000 - lad.ladder(y, 1)["ladder_value"]) > 0)

# --- sintético: secuencia y glidepath ---
seq = gli.sequence_demo()["orders"]
check("secuencia: sin retiros mismo terminal en los 3 órdenes",
      len({round(v["final_no_withdrawal"], 6) for v in seq.values()}) == 1)
check("secuencia: lo malo primero << constante << lo malo al final",
      seq["bad_first"]["final_with_withdrawal"]
      < seq["constant"]["final_with_withdrawal"]
      < seq["good_first"]["final_with_withdrawal"])
check("glidepath pesos extremos y punto medio",
      gli.weight("down", 1, 30) == 0.8 and gli.weight("down", 30, 30) == 0.4
      and abs(gli.weight("up", 1, 30) - 0.4) < 1e-12
      and gli.weight("eq60", 15, 30) == 0.6)
sh = gli.shocks(paths=200, years=30)
r_low = gli.simulate("eq60", 0.03, 30, sh)
r_high = gli.simulate("eq60", 0.06, 30, sh)
check("más retiro => éxito no mayor (mismos shocks)",
      r_low["success_pct"] >= r_high["success_pct"])

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

f = load("factor_summary.json")
check("factores: corte 2026-12-11, común desde 2000, 4 filas",
      f["meta"]["cutoff"] == "2026-12-11"
      and f["meta"]["common_start"] == "2000-05-26" and len(f["rows"]) == 4)
check("factores: múltiplos/CAGR coherentes (26.5 años)",
      all(abs(r["final_multiple"] ** (1 / 26.54) - 1 - r["cagr_pct"] / 100) < 0.002
          for r in f["rows"]))
check("factores: IWF gana ventana 10a más que IWD (régimen declarado)",
      f["rolling"]["IWF"]["10y"]["win_pct"] > f["rolling"]["IWD"]["10y"]["win_pct"])

l = load("ladder_summary.json")
check("escalera: base = capital, rejilla monótona decreciente en shift",
      abs(l["ladder_base"]["ladder_value"] - 100000) < 0.01
      and all(a["ladder_value"] > b["ladder_value"]
              for a, b in zip(l["shift_grid"], l["shift_grid"][1:])))
check("prima realizada: TLT mediana > IEF > 0, ventana actual negativa",
      l["realized_term_premium"]["TLT"]["median_excess_ann_pct"]
      > l["realized_term_premium"]["IEF"]["median_excess_ann_pct"] > 0
      and l["realized_term_premium"]["TLT"]["current_pct"] < 0)
check("rendimientos reales al corte en rango plausible",
      all(0 < v < 10 for v in l["yields_pct"].values()))

fm = load("fedmodel_summary.json")
check("Fed model: Shiller 1871→2023-06 declarado, >1800 meses",
      fm["meta"]["shiller_last_ey"] == "2023-06-01" and fm["meta"]["months"] > 1800)
check("Fed model: gap último = E/P − GS10",
      abs(fm["last_shiller"]["ey_pct"] - fm["last_shiller"]["gs10_pct"]
          - fm["last_shiller"]["gap_pp"]) < 0.02)
check("Fed model: P/E implícito = 100/TNX",
      abs(fm["current_bond"]["implied_pe_to_match"]
          - 100 / fm["current_bond"]["tnx_pct"]) < 0.1)
check("Fed model: quintiles 10a Q5 > Q1 y no monótono (crítica)",
      fm["quintiles_10y"][4]["fwd_real_ann_pct"]
      > fm["quintiles_10y"][0]["fwd_real_ann_pct"]
      > fm["quintiles_10y"][1]["fwd_real_ann_pct"])

g = load("glidepath_summary.json")
check("glidepaths: 5 base, éxito 60/40 > 100% acciones, mediana al revés",
      len(g["base"]) == 5
      and g["base"]["eq60"]["success_pct"] > g["base"]["eq100"]["success_pct"]
      and g["base"]["eq100"]["median_final"] > g["base"]["eq60"]["median_final"])
check("glidepaths: rejilla 25 filas, éxito cae con el retiro (60/40)",
      len(g["grid"]) == 25
      and [x["success_pct"] for x in g["grid"] if x["key"] == "eq60"]
      == sorted((x["success_pct"] for x in g["grid"] if x["key"] == "eq60"),
                reverse=True))

# notebooks ola 7: JSON válido, sin outputs guardados, código ejecutable
for nb_name in ("factores_y_escalera.ipynb", "fed_model_y_secuencia.ipynb"):
    nb = json.loads((ROOT / "notebooks" / nb_name).read_text())
    code = ["\n".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    check(f"notebook {nb_name}: sin outputs guardados",
          all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code"))
    ns = {}
    try:
        for src in code:
            exec(compile(src, nb_name, "exec"), ns)
        ok = True
    except Exception as e:  # noqa: BLE001
        ok = False
        print("  error notebook:", e)
    check(f"notebook {nb_name}: celdas ejecutan contra outputs/", ok)

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 7: todo OK")
sys.exit(1 if FAIL else 0)
