#!/usr/bin/env python3
"""Tests ola 13: amplitud laboral, SLOOS, equiponderado, cobre/oro.
Uso: .venv/bin/python tests/test_wave13.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import labor_breadth as lab
import sloos_credit as slo
import equal_weight_concentration as ew
import copper_gold_ratio as cu

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("buckets quits: fronteras 2,0/2,5/3,0",
      lab.bucket_of(1.5) == "<2,0%" and lab.bucket_of(2.0) == "2,0–2,5%"
      and lab.bucket_of(2.5) == "2,5–3,0%" and lab.bucket_of(3.0) == ">3,0%")
idx = pd.date_range("2020-01-31", periods=24, freq="ME")
x = pd.Series([float(i * i % 17) for i in range(24)], index=idx)
ll = lab.lead_lag(x, x.shift(3), [0, 3])
check("lead-lag sintético: corr 1 en rezago verdadero",
      ll[1]["corr"] == 1.0 and ll[0]["corr"] < 1.0)
check("buckets SLOOS: fronteras 0/10/30",
      slo.bucket_of(-5) == "Aflojando (<0%)"
      and slo.bucket_of(0) == "0–10%" and slo.bucket_of(10) == "10–30%"
      and slo.bucket_of(30) == ">30%")
qidx = pd.date_range("2020-01-01", periods=12, freq="QS")
sloos = pd.Series([0, 25, 10, 30, 0, 0, 40, 0, 0, 0, 0, 0],
                  index=qidx, dtype=float)
usrec = pd.Series([0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0],
                  index=qidx, dtype=float)
loan = pd.Series([5.0] * 12, index=qidx)
eps = slo.tightening_episodes(sloos, usrec, loan)
check("episodios SLOOS: fusión hueco 1T y recesión en 8T",
      len(eps) == 2 and eps[0]["quarters_above"] == 2
      and eps[0]["recession_within_8q"]
      and not eps[1]["recession_within_8q"])
lvl = pd.Series([100, 130, 65, 90],
                index=pd.date_range("2020-01-31", periods=4, freq="ME"))
check("drawdown relativo sintético -50%",
      ew.max_drawdown(lvl)[0] == -50.0)
check("buckets cobre/oro: fronteras -20/-5/5/20",
      cu.bucket_of(-25) == "<−20%" and cu.bucket_of(-20) == "−20 a −5%"
      and cu.bucket_of(0) == "−5 a +5%" and cu.bucket_of(20) == ">+20%")

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

l = load("labor_summary.json")
check("EPOP 80,7% al 2026-11, percentil 93,7; quits 2,1%",
      l["current"]["epop"]["current_pct"] == 80.7
      and l["current"]["epop"]["asof"] == "2026-11-30"
      and l["current"]["epop"]["percentile"] == 93.7
      and l["current"]["quits"]["current_pct"] == 2.1
      and l["current"]["quits"]["asof"] == "2026-10-31")
check("quits adelanta salario: corr 0,63 hoy, 0,81 a 12m",
      l["current"]["corr_quits_wage_same"] == 0.628
      and l["current"]["best_lag_months"] == {"lag": 12, "n": 237,
                                              "corr": 0.811}
      and l["current"]["best_lag_quarters_eci"]["lag"] == 3)
check("buckets quits suman meses JOLTS y salario forward crece",
      sum(b["months"] for b in l["buckets"]) == 311
      and l["buckets"][0]["wage_yoy_fwd12_median_pct"]
      < l["buckets"][2]["wage_yoy_fwd12_median_pct"])

s = load("sloos_summary.json")
check("SLOOS neto +1,7% al 2026-10, crédito +11,6% i.a.",
      s["current"]["sloos_large_pct"] == 1.7
      and s["current"]["asof_quarter"] == "2026-10-01"
      and s["current"]["loan_yoy_pct"] == 11.6)
check("6 episodios >=20%, 3 con recesión en 8T",
      s["current"]["episodes"] == 6
      and s["current"]["episodes_with_recession_8q"] == 3
      and [e["start"][:4] for e in s["episodes"]
           if not e["recession_within_8q"]] == ["1998", "2020", "2022"])
check("SLOOS adelanta al crédito: corr -0,78 a 4T, ~0 hoy",
      s["current"]["corr_sloos_loan_fwd4q"] == -0.776
      and abs(s["current"]["corr_sloos_loan_same"]) < 0.1)
check("bucket >30%: crédito forward negativo, recesión frecuente",
      s["buckets"][3]["loan_yoy_fwd4q_median_pct"] < 0
      and s["buckets"][3]["pct_recession_next8q"] > 40
      and s["buckets"][0]["loan_yoy_fwd4q_median_pct"] > 5)

e = load("equalweight_summary.json")
check("RSP/SPY -24,0% vs pico 2014-06, común 2003-05→2026-11",
      e["current"]["vs_peak_pct"] == -24.0
      and e["current"]["ratio_peak_date"] == "2014-06-30"
      and e["current"]["start_month"] == "2003-05-31"
      and e["current"]["asof_month"] == "2026-11-30")
check("exceso ganado 2003-09, perdido 2020-26",
      e["eras"][0]["excess_cagr_pp"] > 2
      and e["eras"][2]["excess_cagr_pp"] < -2)
check("sin reversión: corr pasado-forward ~0, líder sigue ganando",
      abs(e["current"]["corr_past12_fwd12_excess"]) < 0.15
      and e["reversion_buckets"][2]["fwd12_pct_positive"]
      > e["reversion_buckets"][0]["fwd12_pct_positive"])
check("mezcla RSP: vol y DD crecen con peso, CAGR casi plano",
      all(a["vol_pct"] <= b["vol_pct"] for a, b in
          zip(e["blend_grid"], e["blend_grid"][1:]))
      and abs(e["blend_grid"][-1]["cagr_pct"]
              - e["blend_grid"][0]["cagr_pct"]) < 0.3)

c = load("coppergold_summary.json")
check("Cu/Au percentil 6,0 al 2026-11, +22,3% en 12m, 10a 4,97%",
      c["current"]["ratio_percentile"] == 6.0
      and c["current"]["ratio_chg12_pct"] == 22.3
      and c["current"]["y10_pct"] == 4.97
      and c["current"]["start_month"] == "2000-09-30")
check("corr cambios contemporánea 0,50 pero forward débil",
      c["current"]["corr_changes12"] == 0.502
      and abs(c["buckets"][4]["y_fwd12_median_pp"]) < 0.2
      and c["current"]["strong_up_false_pct"] > 35)
check("régimen roto en 2020s: corr niveles negativa",
      c["eras"][2]["corr_levels"] < 0
      and c["eras"][2]["corr_changes12"] < c["eras"][1]["corr_changes12"])
check("buckets cobre/oro suman meses y rejilla mapea",
      sum(b["months"] for b in c["buckets"]) == 303
      and [g for g in c["scenario_grid"] if g["ratio_chg_pct"] == 30][0]
       ["bucket"] == ">+20%")

# notebooks ola 13
for nb_name in ("amplitud_laboral_y_sloos.ipynb",
                "equiponderado_y_cobre_oro.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 13: todo OK")
sys.exit(1 if FAIL else 0)
