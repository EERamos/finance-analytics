#!/usr/bin/env python3
"""Tests ola 32: gasto federal por función, exportaciones netas,
esports NERD/HERO, mercado total VTI/ITOT.
Uso: .venv/bin/python tests/test_wave32.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import federal_expenditure_composition as fe
import net_exports_contribution as nx
import esports_gaming_nerd_hero as gm
import total_market_vti_itot as tm

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("gasto fed. sintético: 1328,827/7903,978 = 16,81% y buckets",
      fe.share_pct(1328.827, 7903.978) == 16.81
      and fe.bucket_of(7.99) == "Intereses <8% gasto"
      and fe.bucket_of(8) == "8–12%"
      and fe.bucket_of(12) == "12–16%"
      and fe.bucket_of(16) == "Intereses >16% gasto")
check("netas sintético: doméstico 4,3-(-3,21) = 7,51 y buckets",
      nx.domestic_pp(4.3, -3.21) == 7.51
      and nx.bucket_of(-0.51) == "Netas <-0,5 pp"
      and nx.bucket_of(-0.5) == "-0,5–0 pp"
      and nx.bucket_of(0) == "0–0,5 pp"
      and nx.bucket_of(0.5) == "Netas >0,5 pp")
check("mezcla NERD sintética: 50/50 de +10% y 0% = +5% mensual",
      gm.mix_stats(pd.DataFrame({"NERD": [10.0], "HERO": [0.0]}),
                   50)["multiple"] == 1.05
      and gm.beta_to(pd.Series([1.76, -3.52]),
                     pd.Series([2.0, -4.0])) == 0.88
      and gm.FEES_PCT == {"NERD": 0.50, "HERO": 0.50, "ESPO": 0.55})
check("mezcla VTI sintética: 50/50 de +10% y 0% = +5% mensual",
      tm.mix_stats(pd.DataFrame({"VTI": [10.0], "ITOT": [0.0]}),
                   50)["multiple"] == 1.05
      and tm.beta_to(pd.Series([2.058, -4.116]),
                     pd.Series([2.0, -4.0])) == 1.029
      and tm.FEES_PCT == {"VTI": 0.03, "ITOT": 0.03})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("fedexp_summary.json")
check("gasto fed. 23,91% PIB p91,8, salud 30,96%, intereses 16,81%",
      s["current"]["total_gdp_pct"] == 23.91
      and s["current"]["total_gdp_percentile"] == 91.8
      and s["current"]["health_share_pct"] == 30.96
      and s["current"]["social_share_pct"] == 20.98
      and s["current"]["interest_share_pct"] == 16.81
      and s["current"]["defense_share_pct"] == 15.59
      and s["current"]["interest_vs_defense_pp"] == 1.22
      and s["current"]["asof"] == "2026-09-30"
      and s["current"]["bucket_now"] == "Intereses >16% gasto")
check("gasto fed. no anuncia: forward SPY 0,068, bucket <8% solo 4t, 314t",
      s["current"]["corr_forward_spy"] == 0.068
      and s["current"]["corr_defense_health_share"] == -0.865
      and s["buckets"][0]["quarters"] == 4
      and s["buckets"][3]["spy_fwd4_median_pct"] == 18.32
      and sum(b["quarters"] for b in s["buckets"]) == 314
      and s["scenario_grid"][-1]["bucket"] == "Intereses >16% gasto")

p = load("netexports_summary.json")
check("netas -3,21 pp p1,3, PIB 4,3% SAAR, doméstico 7,51 pp",
      p["current"]["net_pp"] == -3.21
      and p["current"]["net_percentile"] == 1.3
      and p["current"]["exp_pp"] == -0.63
      and p["current"]["imp_pp"] == -2.58
      and p["current"]["gdp_pct"] == 4.3
      and p["current"]["domestic_pp"] == 7.51
      and p["current"]["net_median_pp"] == -0.11
      and p["current"]["bucket_now"] == "Netas <-0,5 pp")
check("netas no anuncia: forward SPY -0,007, identidad 0,01 pp, 313t",
      p["current"]["corr_forward_spy"] == -0.007
      and p["current"]["identity_max_err_pp"] == 0.01
      and p["current"]["positive_share_pct"] == 43.1
      and p["buckets"][0]["spy_fwd4_median_pct"] == 12.3
      and sum(b["quarters"] for b in p["buckets"]) == 313
      and p["scenario_grid"][-1]["bucket"] == "Netas >0,5 pp")

c = load("gaming_summary.json")
check("NERD 1,684x CAGR 7,64% vs HERO 10,54% vs ESPO 17,97% vs SPY 14,88%",
      c["current"]["nerd"]["multiple"] == 1.684
      and c["current"]["nerd"]["cagr_pct"] == 7.64
      and c["current"]["hero"]["cagr_pct"] == 10.54
      and c["current"]["espo"]["cagr_pct"] == 17.97
      and c["current"]["spy"]["cagr_pct"] == 14.88
      and c["current"]["months"] == 85
      and c["current"]["start"] == "2019-10-31")
check("nicho esports: corr 0,905, betas SPY 0,88/0,763, DD NERD -59,8%",
      c["current"]["corr_nerd_hero"] == 0.905
      and c["current"]["beta_nerd_spy"] == 0.88
      and c["current"]["beta_hero_spy"] == 0.763
      and c["current"]["nerd"]["max_dd_monthly_pct"] == -59.8
      and c["current"]["espo_own"]["cagr_pct"] == 18.6
      and c["current"]["fees_pct"]["NERD"] == 0.5
      and c["scenario_grid"][3]["cagr_pct"] == 9.2
      and c["eras"][2]["spy_pct"] == 56.7)

v = load("totalmarket_summary.json")
check("VTI 9,911x CAGR 10,57% vs ITOT 10,43% vs SPY 10,5%, comisiones 0,03%",
      v["current"]["vti"]["multiple"] == 9.911
      and v["current"]["vti"]["cagr_pct"] == 10.57
      and v["current"]["itot"]["cagr_pct"] == 10.43
      and v["current"]["spy"]["cagr_pct"] == 10.5
      and v["current"]["months"] == 274
      and v["current"]["start"] == "2004-01-23"
      and v["current"]["fees_pct"] == {"VTI": 0.03, "ITOT": 0.03})
check("mercado total = beta: corr 0,998, betas SPY 1,029/1,021, TE 1,028%",
      v["current"]["corr_vti_itot"] == 0.998
      and v["current"]["beta_vti_spy"] == 1.029
      and v["current"]["beta_itot_spy"] == 1.021
      and v["current"]["tracking_te_pct"] == 1.028
      and v["current"]["vti_win_months_pct"] == 54.7
      and v["current"]["vti_dist_growth_pct"] == 8.22
      and v["current"]["itot_dist_growth_pct"] == 8.74
      and v["scenario_grid"][3]["cagr_pct"] == 10.5
      and v["eras"][0]["vti_pct"] == 15.7)

# notebooks ola 32
for nb_name in ("gasto_federal_y_exportaciones_netas.ipynb",
                "esports_y_mercado_total.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 32: todo OK")
sys.exit(1 if FAIL else 0)
