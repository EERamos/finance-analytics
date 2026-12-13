#!/usr/bin/env python3
"""Tests ola 27: composición del ingreso personal, patrimonio
neto Z.1, robótica ROBO/BOTZ, small cap calidad/dividendo
DGRS/XSHD. Uso: .venv/bin/python tests/test_wave27.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import personal_income_composition as pin
import household_net_worth as nw
import robotics_robo_botz as rb
import smallcap_quality_dividend as sq

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("ingreso sintético: cuota salarial 48,94% y buckets 10/15/20%",
      pin.share_pct(13658.7, 27909.1) == 48.94
      and pin.real_per_capita(18460.3, 343190) == 53790.0
      and pin.bucket_of(9.99) == "Transferencias <10%"
      and pin.bucket_of(10) == "10–15%"
      and pin.bucket_of(15) == "15–20%"
      and pin.bucket_of(20) == "Transferencias >20%")
check("patrimonio sintético: ratio 810,5% y buckets 0/5/10%",
      nw.ratio_pct(196262455, 24215.0) == 810.5
      and nw.bucket_of(-0.01) == "Destrucción (<0%)"
      and nw.bucket_of(0) == "Crecimiento (0–5%)"
      and nw.bucket_of(5) == "Fuerte (5–10%)"
      and nw.bucket_of(10) == "Euforia (>10%)")
check("mezcla ROBO sintética: 50/50 de +10% y 0% = +5% mensual",
      rb.mix_stats(pd.DataFrame({"ROBO": [10.0], "BOTZ": [0.0]}),
                   50)["multiple"] == 1.05
      and rb.beta_to(pd.Series([2.67, -5.34]),
                     pd.Series([2.0, -4.0])) == 1.335
      and rb.capture(pd.Series([11.16, -14.53]),
                     pd.Series([10.0, -10.0]))["down_capture"] == 1.453)
check("mezcla DGRS sintética: 50/50 de +10% y 0% = +5% mensual",
      sq.mix_stats(pd.DataFrame({"DGRS": [10.0], "XSHD": [0.0]}),
                   50)["multiple"] == 1.05
      and sq.beta_to(pd.Series([1.884, -3.768]),
                     pd.Series([2.0, -4.0])) == 0.942)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

i = load("personalincome_summary.json")
check("ingreso: salarios 48,94%, transferencias 18,9% p97,8, cuña 12,23%",
      i["current"]["wage_share_pct"] == 48.94
      and i["current"]["transfer_share_pct"] == 18.9
      and i["current"]["transfer_percentile"] == 97.8
      and i["current"]["transfer_max_pct"] == 33.48
      and i["current"]["tax_wedge_pct"] == 12.23
      and i["current"]["asof"] == "2026-10-31"
      and i["current"]["bucket_now"] == "15–20%")
check("ingreso real: +1,27% i.a., per cápita derivado 53790, buckets 801 meses",
      i["current"]["rdpi_yoy_pct"] == 1.27
      and i["current"]["rpc_usd"] == 53790.0
      and i["current"]["corr_transfer_wage_share"] == -0.965
      and i["current"]["corr_forward_spy"] == 0.178
      and i["buckets"][0]["spy_fwd12_median_pct"] is None
      and i["buckets"][3]["months"] == 11
      and sum(b["months"] for b in i["buckets"]) == 801
      and i["scenario_grid"][-1]["bucket"] == "Transferencias >20%")

n = load("networth_summary.json")
check("patrimonio 196,26 billones, 810,5% del ingreso p98,9, pico 197,59",
      n["current"]["nw_trn"] == 196.26
      and n["current"]["nw_dspi_pct"] == 810.5
      and n["current"]["nw_dspi_percentile"] == 98.9
      and n["current"]["nw_peak_trn"] == 197.59
      and n["current"]["nw_yoy_pct"] == 8.65
      and n["current"]["asof"] == "2026-09-30"
      and n["current"]["bucket_now"] == "Fuerte (5–10%)")
check("efecto riqueza se desvanece: corr PCE 0,581 contemporánea, 0,122 forward",
      n["current"]["corr_wealth_pce_yoy"] == 0.581
      and n["current"]["corr_forward_pce"] == 0.122
      and n["current"]["corr_forward_spy"] == -0.163
      and n["current"]["fin_share_pct"] == 70.5
      and n["buckets"][0]["recession_share_pct"] == 43.8
      and sum(b["quarters"] for b in n["buckets"]) == 298
      and n["scenario_grid"][-1]["bucket"] == "Euforia (>10%)")

r = load("robotics_summary.json")
check("ROBO 2,482x CAGR 9,36% vs BOTZ 7,69% vs QQQ 19,14% vs SPY 14,52%",
      r["current"]["robo"]["multiple"] == 2.482
      and r["current"]["robo"]["cagr_pct"] == 9.36
      and r["current"]["botz"]["cagr_pct"] == 7.69
      and r["current"]["qqq"]["cagr_pct"] == 19.14
      and r["current"]["spy"]["cagr_pct"] == 14.52
      and r["current"]["months"] == 122
      and r["current"]["start"] == "2016-09-13")
check("mismo envoltorio: corr 0,944, con QQQ 0,872, betas 1,335/1,329",
      r["current"]["corr_robo_botz"] == 0.944
      and r["current"]["corr_robo_qqq"] == 0.872
      and r["current"]["corr_robo_igv"] == 0.669
      and r["current"]["beta_robo_spy"] == 1.335
      and r["current"]["beta_botz_spy"] == 1.329
      and r["current"]["robo_own"]["cagr_pct"] == 8.23
      and r["scenario_grid"][3]["cagr_pct"] == 8.61
      and r["eras"][2]["qqq_pct"] == 128.2)

q = load("smallquality_summary.json")
check("DGRS 2,143x CAGR 7,99% vs XSHD -1,46% vs IWM 8,72% vs SPY 14,47%",
      q["current"]["dgrs"]["multiple"] == 2.143
      and q["current"]["dgrs"]["cagr_pct"] == 7.99
      and q["current"]["xshd"]["cagr_pct"] == -1.46
      and q["current"]["iwm"]["cagr_pct"] == 8.72
      and q["current"]["spy"]["cagr_pct"] == 14.47
      and q["current"]["months"] == 119
      and q["current"]["start"] == "2016-12-08")
check("yield que se paga: 2,25%/5,35%, crec. dist. 7,14%/-5,35%, betas 0,942/0,912",
      q["current"]["dgrs_dist_yield_pct"] == 2.25
      and q["current"]["xshd_dist_yield_pct"] == 5.35
      and q["current"]["dgrs_dist_growth_pct"] == 7.14
      and q["current"]["xshd_dist_growth_pct"] == -5.35
      and q["current"]["beta_dgrs_iwm"] == 0.942
      and q["current"]["beta_xshd_iwm"] == 0.912
      and q["current"]["corr_dgrs_xshd"] == 0.933
      and q["scenario_grid"][3]["cagr_pct"] == 3.25
      and q["eras"][2]["xshd_pct"] == -15.9)

# notebooks ola 27
for nb_name in ("ingreso_personal_y_patrimonio.ipynb",
                "robotica_y_small_calidad.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 27: todo OK")
sys.exit(1 if FAIL else 0)
