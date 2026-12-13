#!/usr/bin/env python3
"""Tests de la serie backtests: sintéticos + consistencia de artefactos."""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backtests"))
from build_backtests import dca_vs_lump, calendar_returns  # noqa: E402

fails = []
def check(name, cond):
    print(("OK  " if cond else "FAIL"), name)
    if not cond: fails.append(name)

idx = pd.date_range("2020-01-31", periods=25, freq="ME")
rising = pd.Series([100 * 1.02 ** i for i in range(25)], index=idx)
falling = pd.Series([100 * 0.98 ** i for i in range(25)], index=idx)
flat = pd.Series([100.0] * 25, index=idx)
check("mercado alcista: lump gana todas las ventanas",
      (dca_vs_lump(rising, 12)["diff_pct"] > 0).all())
check("mercado bajista: DCA gana todas las ventanas",
      (dca_vs_lump(falling, 12)["diff_pct"] < 0).all())
r = dca_vs_lump(flat, 12, cost_bp=0)
check("mercado plano sin costes: empate exacto",
      (r["diff_pct"].abs() < 1e-9).all() and abs(r["lump"].iloc[0] - 12000) < 1e-6)
r10 = dca_vs_lump(flat, 12, cost_bp=10)
check("coste 10pb en plano: ambos pierden 0.10%",
      abs(r10["lump"].iloc[0] - 11988) < 1e-6
      and abs(r10["dca"].iloc[0] - 11988) < 1e-6)
check("nº de ventanas = meses - horizonte", len(r) == 13)

cal = calendar_returns(pd.Series([100, 110, 99],
      index=pd.to_datetime(["2020-12-31", "2021-12-31", "2022-12-31"])))
check("retornos calendario", cal == {"2021": 10.0, "2022": -10.0})

# artefactos reales
data = json.loads((ROOT / "outputs/backtests_summary.json").read_text())
js = (ROOT / "docs/backtests/backtests-data.js").read_text()
check("JS de datos == JSON resumen",
      json.loads(js.removeprefix("window.BACKTESTS_DATA = ").rstrip(";\n")) == data)
cut = data["meta"]["cutoff"]
for page in ["index.html", "dca-vs-lump-sum.html", "cartera-60-40.html",
             "oro.html", "usd-mxn.html"]:
    html = (ROOT / "docs/backtests" / page).read_text()
    check(f"{page}: disclaimer + corte + metodología",
          "no es" in html and "asesoramiento de inversión" in html
          and cut in html and "Metodología" in html)
for key in ["p6040", "oro"]:
    ch = data[key]["chart"]
    check(f"{key}: series semanales alineadas y finitas",
          all(len(v) == len(ch["dates"]) and all(x > 0 for x in v)
              for v in ch["series"].values()))
h = data["dca"]["horizons"]["12"]
check("histograma DCA suma las ventanas",
      sum(h["hist_counts"]) == h["windows"])
check("MXN: spot final coherente con depreciación",
      abs((data["mxn"]["spot_end"] / data["mxn"]["spot_start"]) ** (1 / 23.03)
          - 1 - data["mxn"]["depreciation_cagr_pct"] / 100) < 0.002)
check("60/40 2022 negativo y peor que SPY solo",
      data["p6040"]["year_2022"]["rebalanceado"]
      < data["p6040"]["year_2022"]["spy"] < 0)

print(f"\n{len(fails)} fallos" if fails else "\ntodo OK")
sys.exit(1 if fails else 0)
