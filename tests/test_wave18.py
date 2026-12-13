#!/usr/bin/env python3
"""Tests ola 18: ahorro personal, inventarios, municipales MUB/AGG,
high yield vs investment grade.
Uso: .venv/bin/python tests/test_wave18.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import personal_savings as sav
import inventories_cycle as inv
import municipal_bonds as mu
import high_yield_vs_ig as hy

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("excedente sintético: (12-7,31)% de 24.496/12 = 95,7 mil M",
      sav.excess_monthly_bn(12, 7.31, 24496) == 95.7
      and sav.monthly_saving_bn(4, 24496) == 81.7
      and sav.excess_monthly_bn(7.31, 7.31, 24496) == 0.0)
check("buckets ahorro: fronteras 4/7/10",
      sav.bucket_of(3) == "Ahorro <4%" and sav.bucket_of(4) == "4–7%"
      and sav.bucket_of(7) == "7–10%"
      and sav.bucket_of(10) == "Ahorro >10%")
check("buckets inventarios: fronteras -3/0/3",
      inv.bucket_of(-6) == "Ratio cae <−3% i.a."
      and inv.bucket_of(-3) == "−3–0%" and inv.bucket_of(0) == "0–3%"
      and inv.bucket_of(3) == "Ratio sube >3% i.a.")
check("TEY sintético: 3,36/(1-0,22)=4,31; AGG tras imp. 3,24",
      mu.tax_equivalent_yield(3.36, 22) == 4.31
      and mu.after_tax_yield(4.15, 22) == 3.24
      and mu.breakeven_bracket(3.36, 4.15) == 19.0
      and mu.tax_equivalent_yield(3.36, 0) == 3.36)
check("beta sintética: activo = 0,8 × IEF",
      hy.beta_to(pd.Series([0.8, -1.6, 2.4, -3.2]),
                 pd.Series([1.0, -2.0, 3.0, -4.0])) == 0.8
      and hy.implied_return(0.788, 10) == 7.88
      and hy.implied_return(0.131, -10) == -1.31)
dist = pd.DataFrame(
    {"HYG_close_unadj": [100.0, 100.0, 100.0],
     "HYG_dist": [0.0, 0.5, 0.5]},
    index=pd.to_datetime(["2020-01-31", "2020-02-29", "2020-03-31"]))
dec = hy.decomposition(dist, "HYG", dist.index)
check("descomposición sintética: carry 0,5%/mes = 6% anual, precio 0",
      dec["carry_ann_pct"] == 6.0 and dec["price_ann_pct"] == 0.0
      and dec["months"] == 2)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("savings_summary.json")
check("ahorro 4,1% (percentil 8,6; mediana 8,2%) al 2026-10",
      s["current"]["rate_pct"] == 4.1
      and s["current"]["rate_percentile"] == 8.6
      and s["current"]["rate_median_pct"] == 8.2
      and s["current"]["rate_max_pct"] == 31.8
      and s["current"]["asof"] == "2026-10-31"
      and s["current"]["months"] == 814)
check("ingreso real +1,61% i.a.; excedente pico 2,22 -> hoy 0,01",
      s["current"]["rdpi_yoy_pct"] == 1.61
      and s["current"]["rate_2019_mean_pct"] == 7.31
      and s["current"]["excess_peak_trn"] == 2.22
      and s["current"]["excess_peak_date"] == "2021-09-30"
      and s["current"]["excess_now_trn"] == 0.01
      and s["current"]["corr_rate_rdpi_fwd12"] == -0.062
      and sum(b["months"] for b in s["buckets"]) == 814
      and s["scenario_grid"][-1]["excess_monthly_bn"] == 95.8)

i = load("inventories_summary.json")
check("ISRATIO 1,33 (percentil 34,1; -6,34% i.a.) al 2026-09",
      i["current"]["isr"] == 1.33
      and i["current"]["isr_percentile"] == 34.1
      and i["current"]["isr_yoy_pct"] == -6.34
      and i["current"]["asof"] == "2026-09-30"
      and i["current"]["businv_trn"] == 2.87
      and i["current"]["ipman_yoy_pct"] == 0.98)
check("ratio sube >3%: IPMAN +6m -0,32%, recesión 16,4% de meses",
      i["buckets"][3]["ipman_fwd6_median_pct"] == -0.32
      and i["buckets"][3]["recession_share_pct"] == 16.4
      and i["buckets"][0]["recession_share_pct"] == 0.0
      and sum(b["months"] for b in i["buckets"]) == 405
      and i["current"]["corr_same"] == -0.579
      and i["current"]["best_lag_corr"] == -0.614
      and len(i["episodes"]) == 3
      and i["episodes"][1]["isr_max_in"] == 1.48)

m = load("muni_summary.json")
check("MUB CAGR 2,99% vs AGG 2,86% desde 2007-09 (230 meses)",
      m["current"]["mub"]["cagr_pct"] == 2.99
      and m["current"]["agg"]["cagr_pct"] == 2.86
      and m["current"]["months"] == 230
      and m["current"]["start"] == "2007-09-10"
      and m["current"]["mub"]["max_dd_monthly_pct"] == -11.6)
check("yield dist. MUB 3,36% vs AGG 4,15%; equilibrio tramo 19%",
      m["current"]["mub_dist_yield_pct"] == 3.36
      and m["current"]["agg_dist_yield_pct"] == 4.15
      and m["current"]["breakeven_bracket_pct"] == 19.0
      and m["scenario_grid"][11]["tey_pct"] == 4.31
      and m["scenario_grid"][-1]["agg_after_tax_pct"] == 2.49
      and m["eras"][2]["mub_pct"] == -3.2)

h = load("highyield_summary.json")
check("HYG CAGR 4,68% vs LQD 3,84% desde 2007-04 (235 meses)",
      h["current"]["hyg"]["cagr_pct"] == 4.68
      and h["current"]["lqd"]["cagr_pct"] == 3.84
      and h["current"]["months"] == 235
      and h["current"]["start"] == "2007-04-11")
check("carry HYG 6,20% precio -1,14%; LQD 3,94%/+0,15%",
      h["current"]["hyg"]["carry_ann_pct"] == 6.2
      and h["current"]["hyg"]["price_ann_pct"] == -1.14
      and h["current"]["lqd"]["carry_ann_pct"] == 3.94
      and h["current"]["lqd"]["price_ann_pct"] == 0.15)
check("beta IEF LQD 0,788 vs HYG 0,131; exceso ajustado 3,13%",
      h["current"]["lqd"]["beta_ief"] == 0.788
      and h["current"]["hyg"]["beta_ief"] == 0.131
      and h["current"]["adj_excess_ann_pct"] == 3.13
      and h["current"]["excess_ann_pct"] == 0.98
      and h["current"]["hy_oas_pct"] == 3.76
      and h["current"]["ig_oas_pct"] == 0.97
      and h["current"]["oas_history_start"] == "2023-12-12"
      and h["scenario_grid"][-1]["lqd_implied_pct"] == 7.88)

# notebooks ola 18
for nb_name in ("ahorro_e_inventarios.ipynb",
                "municipales_y_high_yield.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 18: todo OK")
sys.exit(1 if FAIL else 0)
