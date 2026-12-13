#!/usr/bin/env python3
"""Tests ola 15: fiscal, comercio/pass-through, energía limpia,
correlación bono-acción. Uso: .venv/bin/python tests/test_wave15.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import fiscal_sustainability as fs
import trade_import_prices as tr
import clean_energy_relative as ce
import bond_equity_correlation as be

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
s = fs.sensitivity(120.0, 1.0, 20.0, 20.0)
check("sensibilidad fiscal: +1pp sobre deuda 120% PIB = +1,2% PIB",
      s["extra_interest_gdp_pp"] == 1.2
      and s["extra_interest_revenue_pp"] == 6.0
      and s["new_interest_revenue_pct"] == 26.0
      and fs.sensitivity(120.0, 0.0, 20.0, 20.0)
      ["new_interest_revenue_pct"] == 20.0)
check("buckets importación: fronteras 0/3/6",
      tr.bucket_of(-1) == "Importación <0%" and tr.bucket_of(0) == "0–3%"
      and tr.bucket_of(3) == "3–6%"
      and tr.bucket_of(6) == "Importación >6%")
idx = pd.date_range("2020-01-31", periods=36, freq="ME")
x = pd.Series([float(i * i % 19) for i in range(36)], index=idx)
ll = tr.lag_corrs(x, x.shift(2), [0, 2])
check("lag-corrs sintético: corr 1 cuando y rezaga 2 meses",
      ll[1]["corr"] == 1.0 and ll[0]["corr"] < 1.0)
reg = tr.ols(x, 2.0 + 0.5 * x)
check("OLS sintético recupera pendiente/intercepto",
      reg["slope"] == 0.5 and reg["intercept"] == 2.0
      and reg["corr"] == 1.0)
rets = pd.DataFrame({"XLE": [10.0, -10.0], "ICLN": [20.0, 0.0],
                     "TAN": [0.0, 20.0], "SPY": [5.0, 5.0]})
check("mezcla limpia sintética: 0% = XLE, 100% = cesta 50/50",
      list(ce.blend_returns(rets, 0)) == [10.0, -10.0]
      and list(ce.blend_returns(rets, 100)) == [10.0, 10.0]
      and list(ce.blend_returns(rets, 50)) == [10.0, 0.0])
check("régimen inflación: fronteras 2/4/6 (ola 10)",
      be.regime_of(1.9) == "Baja <2%"
      and be.regime_of(2) == "Moderada 2–4%"
      and be.regime_of(4) == "Alta 4–6%"
      and be.regime_of(6) == "Muy alta >6%")
check("60/40 sintético: 0,6/0,4 mensual",
      list(be.portfolio_6040(pd.DataFrame(
          {"SPY": [10.0], "IEF": [-5.0]}))) == [4.0])
a = pd.Series([1.0, 2.0, 3.0, 4.0])
check("correlación rodante sintética: series idénticas = 1",
      be.rolling_corr(a, a, 3).iloc[-1] == 1.0)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

f = load("fiscal_summary.json")
check("deuda 121,19% PIB al 2026-04 pct 97,1; déficit 5,75% en 2025",
      f["current"]["debt"]["current"] == 121.19
      and f["current"]["debt"]["asof"] == "2026-04-01"
      and f["current"]["debt"]["percentile"] == 97.1
      and f["current"]["deficit"]["current"] == 5.75)
check("intereses/ingresos 21,79% (+8,8 pp en 5a), primario 1,81%",
      f["current"]["interest_revenue"]["current"] == 21.79
      and f["current"]["interest_revenue_change_5y_pp"] == 8.8
      and f["current"]["primary_deficit_latest_pct_gdp"] == 1.81
      and f["current"]["interest_gdp"]["current"] == 4.02)
check("rejilla fiscal: +1 pp -> intereses/ingresos 28,94%",
      [g for g in f["scenario_grid"] if g["delta_pp"] == 1][0]
      ["new_interest_revenue_pct"] == 28.94
      and f["decades"][-1]["era"] == "2020s")

t = load("trade_summary.json")
check("balanza -120,3 mil M al 2026-10, -3,61% PIB, 12m -921,7",
      t["current"]["balance_monthly_busd"] == -120.3
      and t["current"]["balance_asof"] == "2026-10-31"
      and t["current"]["balance_gdp_pct"] == -3.61
      and t["current"]["balance_12m_busd"] == -921.7)
check("importación +8,1% i.a. pct 86,9 vs IPC 3,73%",
      t["current"]["import_price_yoy_pct"] == 8.1
      and t["current"]["import_price_percentile"] == 86.9
      and t["current"]["cpi_yoy_pct"] == 3.73
      and t["current"]["imports_yoy_3m_pct"] == 25.7)
check("pass-through rápido y parcial: mejor rezago 1m, pendiente <0,2",
      t["current"]["best_lag_months"] == 1
      and t["current"]["best_lag_corr"] == 0.666
      and t["regressions"]["lag0"]["slope"] == 0.174
      and t["regressions"]["lag6"]["slope"] < t["regressions"]["lag0"]
      ["slope"]
      and sum(b["months"] for b in t["buckets"]) == 466)

c = load("cleanenergy_summary.json")
check("XLE 2,497x vs ICLN 0,426x y TAN 0,195x desde 2008-06",
      c["assets"]["XLE"]["multiple"] == 2.497
      and c["assets"]["ICLN"]["multiple"] == 0.426
      and c["assets"]["TAN"]["multiple"] == 0.195
      and c["current"]["start"] == "2008-06-30"
      and c["current"]["months"] == 221)
check("relativos bajo pico: ICLN/XLE -86,2%, TAN/XLE -93,5%",
      c["relative"]["ICLN"]["below_peak_pct"] == -86.2
      and c["relative"]["TAN"]["below_peak_pct"] == -93.5
      and c["relative"]["ICLN"]["peak_date"] == "2021-01-31")
check("eras: limpia gana 2020-21, fósil arrasa 2022-26; rejilla monótona",
      c["eras"][2]["TAN"] > c["eras"][2]["XLE"]
      and c["eras"][3]["XLE"] > 20 > c["eras"][3]["ICLN"]
      and all(c["scenario_grid"][i]["cagr_pct"]
              > c["scenario_grid"][i + 1]["cagr_pct"]
              for i in range(len(c["scenario_grid"]) - 1)))

b = load("bondequity_summary.json")
check("corr rodante 36m +0,34 pct 83,2 al 2026-11; inflación 3,73%",
      b["current"]["roll36_current"] == 0.34
      and b["current"]["roll36_percentile"] == 83.2
      and b["current"]["inflation_yoy_pct"] == 3.73
      and b["current"]["months"] == 291)
check("régimen manda: corr -0,303 en 2-4% vs +0,636 en >6%",
      b["regimes"][1]["corr_spy_ief"] == -0.303
      and b["regimes"][3]["corr_spy_ief"] == 0.636
      and b["regimes"][3]["months"] == 16
      and b["regimes"][3]["p6040_ann_mean_pct"] < 0
      < b["regimes"][1]["p6040_ann_mean_pct"])
check("60/40 6,832x DD -29,5%; forward tras corr alta no castiga",
      b["current"]["p6040"]["multiple"] == 6.832
      and b["current"]["p6040"]["max_dd_pct"] == -29.5
      and b["corr_buckets"][3]["p6040_fwd12_median_pct"]
      > b["corr_buckets"][0]["p6040_fwd12_median_pct"]
      and sum(r["months"] for r in b["regimes"]) == 291)

# notebooks ola 15
for nb_name in ("fiscal_y_comercio.ipynb",
                "energia_limpia_y_correlacion.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 15: todo OK")
sys.exit(1 if FAIL else 0)
