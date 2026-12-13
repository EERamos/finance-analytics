#!/usr/bin/env python3
"""Tests ola 9: internacional, efectivo real, covered call, crédito.
Uso: .venv/bin/python tests/test_wave9.py"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk"):
    sys.path.insert(0, str(ROOT / d))
import international_diversification as intl
import cash_real_yields as cash
import covered_call as cc
import credit_spreads as cred

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético: Fisher y escenarios ---
check("Fisher real < simple si inflación > 0",
      cash.fisher_real(4.25, 3.0) < 1.25
      and abs(cash.fisher_real(4.25, 3.0) - 1.214) < 0.001)
check("Fisher con inflación 0 = nominal",
      abs(cash.fisher_real(4.25, 0.0) - 4.25) < 1e-12)
grid = cash.scenario_grid(4.25)
check("rejilla efectivo monótona decreciente en inflación",
      all(a["real_fisher_pct"] > b["real_fisher_pct"]
          for a, b in zip(grid, grid[1:])))
check("breakeven impago = spread/LGD",
      abs(cred.breakeven_default_pct(3.76, 60) - 6.267) < 0.001
      and cred.breakeven_default_pct(3.76, 30)
      > cred.breakeven_default_pct(3.76, 80))

# --- sintético: poder adquisitivo e índice real ---
idx = pd.date_range("2020-01-01", periods=25, freq="MS")
flat = cash.real_cash_index(pd.Series([0.0] * 25, index=idx),
                            pd.Series([100.0] * 25, index=idx))
check("sin tipo ni inflación: poder adquisitivo plano",
      abs(flat.iloc[-1] - 1) < 1e-9)
infl = cash.real_cash_index(pd.Series([0.0] * 25, index=idx),
                            pd.Series(100 * 1.01 ** np.arange(25), index=idx))
check("inflación sin tipo: poder adquisitivo cae ~21%",
      0.75 < infl.iloc[-1] < 0.82)

# --- sintético: captura covered call ---
monthly = pd.DataFrame({"SPY": [0.10, -0.10, 0.02, -0.02],
                        "JEPI": [0.06, -0.05, 0.01, -0.01]})
cap = cc.capture(monthly, "JEPI", "SPY")
check("captura ↑50%/↓50% en sintético",
      abs(cap["up_capture_pct"] - 58.3) < 0.1
      and cap["down_capture_pct"] == 50.0)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

i = load("international_summary.json")
check("internacional: común 2003-09-29 (AGG), corte 2026-12-11",
      i["meta"]["common_start"] == "2003-09-29"
      and i["meta"]["cutoff"] == "2026-12-11" and len(i["rows"]) == 6)
rows = {r["key"]: r for r in i["rows"]}
check("60/30/10 < SPY en CAGR y Sharpe, DD peor (esta muestra)",
      rows["global60"]["cagr_pct"] < rows["spy100"]["cagr_pct"]
      and rows["global60"]["sharpe"] < rows["spy100"]["sharpe"]
      and rows["global60"]["max_dd_pct"] < rows["spy100"]["max_dd_pct"])
solo = {r["ticker"]: r for r in i["solo"]}
check("EFA/EEM corr alta con SPY; EFA bate a SPY <20% a 10a",
      solo["EFA"]["corr_vs_spy"] > 0.8 and solo["EEM"]["corr_vs_spy"] > 0.75
      and solo["EFA"]["rolling_vs_spy"]["10y"]["win_pct"] < 20)
check("rejilla intl 0-50% monótona decreciente en CAGR",
      len(i["grid_intl"]) == 11
      and all(a["cagr_pct"] >= b["cagr_pct"]
              for a, b in zip(i["grid_intl"], i["grid_intl"][1:])))
check("ratio EFA/SPY muy por debajo del pico 2007",
      i["long_block"]["ratio_dd_from_peak_pct"] < -50
      and i["long_block"]["ratio_max_date"].startswith("2007"))

c = load("cash_summary.json")
cur = c["current"]
check("efectivo: real = nominal - inflación (identidad)",
      abs(cur["nominal_monthly_pct"] - cur["inflation_yoy_pct"]
          - cur["real_simple_pp"]) < 0.011)
check("real negativo >30% de meses desde 1948",
      c["stats"]["real"]["pct_negative"] > 30
      and c["stats"]["real"]["start"] == "1948-01-01")
pp = {p["start"][:4]: p for p in c["purchasing_power"]}
check("poder adquisitivo desde 2000 < 1 (perdió contra IPC)",
      pp["2000"]["real_multiple"] < 1 and pp["1954"]["real_multiple"] > 1)
check("rodante 10a real: mediana positiva pero negativo >25%",
      c["rolling10y_real"]["median_pct"] > 0
      and c["rolling10y_real"]["pct_negative"] > 25)
check("eras: 2008-2021 real medio negativo, 1983-2007 positivo",
      c["eras"][3]["real_mean_pp"] < 0 < c["eras"][2]["real_mean_pp"])

v = load("coveredcall_summary.json")
check("covered call: JEPI desde 2020 sin GFC declarado",
      v["jepi_block"]["start"] == "2020-05-21" and "GFC" in v["meta"]["note"])
jepi = {r["ticker"]: r for r in v["jepi_block"]["solo"]}
qyld = {r["ticker"]: r for r in v["qyld_block"]["solo"]}
check("JEPI CAGR < SPY, vol menor, captura ↑>↓",
      jepi["JEPI"]["cagr_pct"] < jepi["SPY"]["cagr_pct"]
      and jepi["JEPI"]["vol_pct"] < jepi["SPY"]["vol_pct"]
      and jepi["JEPI"]["up_capture_pct"] > jepi["JEPI"]["down_capture_pct"])
check("QYLD captura ↑<↓ y nunca bate a QQQ a 3a",
      qyld["QYLD"]["up_capture_pct"] < qyld["QYLD"]["down_capture_pct"]
      and qyld["QYLD"]["rolling_vs_bench"]["3y"]["win_pct"] == 0.0)
dec = v["decomposition"]
check("QYLD: yield 12m >10% con precio erosionado >30%",
      dec["QYLD"]["trailing12m_yield_pct"] > 10
      and dec["QYLD"]["price_change_pct"] < -30)
check("rejilla SPY/JEPI: CAGR decrece y vol decrece con JEPI",
      all(a["cagr_pct"] >= b["cagr_pct"] and a["vol_pct"] >= b["vol_pct"]
          for a, b in zip(v["grids"]["spy_jepi"],
                          v["grids"]["spy_jepi"][1:])))
check("ventana COVID: JEPI hueco declarado (None)",
      v["windows"][0]["JEPI"] is None and v["windows"][0]["QYLD"] < 0)

k = load("credit_summary.json")
check("crédito: Baa percentil bajo, OAS solo ~3a declarado",
      k["stats"]["BAA10Y"]["percentile"] < 25
      and k["meta"]["oas_start"] == "2023-12-12"
      and "licencia" in k["meta"]["note"])
check("Baa máximo GFC >6 pp en 2008",
      k["stats"]["BAA10Y"]["max_pct"] > 6
      and k["stats"]["BAA10Y"]["max_date"].startswith("2008"))
ksolo = {r["ticker"]: r for r in k["solo"]}
check("HYG corr SPY alta; LQD DD peor que IEF; HYG CAGR > IEF",
      ksolo["HYG"]["corr_vs_spy"] > 0.6
      and ksolo["LQD"]["max_dd_pct"] < ksolo["IEF"]["max_dd_pct"]
      and ksolo["HYG"]["cagr_pct"] > ksolo["IEF"]["cagr_pct"])
fwd = k["forward_1y_by_baa_quintile"]
check("forward HYG Q5 > Q1 tras spread ancho (solapado)",
      len(fwd) == 5 and fwd[4]["HYG"] > fwd[0]["HYG"])
check("rejilla HYG en bonos: vol monótona creciente",
      len(k["grid_hyg"]) == 9
      and all(a["vol_pct"] <= b["vol_pct"]
              for a, b in zip(k["grid_hyg"], k["grid_hyg"][1:])))
check("escenario HY: breakeven decrece con LGD",
      all(a["breakeven_default_pct"] > b["breakeven_default_pct"]
          for a, b in zip(k["scenario_grid_hy"],
                          k["scenario_grid_hy"][1:])))

# notebooks ola 9
for nb_name in ("internacional_y_efectivo.ipynb",
                "covered_call_y_credito.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 9: todo OK")
sys.exit(1 if FAIL else 0)
