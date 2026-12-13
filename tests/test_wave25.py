#!/usr/bin/env python3
"""Tests ola 25: gasto en construcción, cuota e-commerce,
ciberseguridad CIBR/HACK, calidad/dividendo internacional
IQLT/VIGI. Uso: .venv/bin/python tests/test_wave25.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import construction_spending as cs
import ecommerce_retail as ec
import cybersecurity_cibr_hack as cy
import intl_quality_dividend as iq

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("construcción sintético: cuota 39% y buckets -10/0/10",
      cs.residential_share(864.9, 2215.7) == 39.0
      and cs.bucket_of(-10.01) == "Desplome (<−10%)"
      and cs.bucket_of(-10) == "Caída (−10–0%)"
      and cs.bucket_of(0) == "Crecimiento (0–10%)"
      and cs.bucket_of(10) == "Boom (>10%)")
check("e-commerce sintético: total implícito y buckets 0/0,5/1 pp",
      ec.implied_total(347.3, 17.9) == 1940.2
      and ec.bucket_of(-0.01) == "Retroceso (<0 pp)"
      and ec.bucket_of(0) == "Adopción lenta (0–0,5 pp)"
      and ec.bucket_of(0.5) == "Adopción (0,5–1 pp)"
      and ec.bucket_of(1) == "Salto (>1 pp)")
check("mezcla CIBR sintética: 50/50 de +10% y 0% = +5% mensual",
      cy.mix_stats(pd.DataFrame({"CIBR": [10.0], "HACK": [0.0]}),
                   50)["multiple"] == 1.05
      and cy.beta_to(pd.Series([1.99, -3.98]),
                     pd.Series([2.0, -4.0])) == 0.995
      and cy.capture(pd.Series([10.51, -8.72]),
                     pd.Series([10.0, -10.0]))["up_capture"] == 1.051)
check("mezcla IQLT sintética: 50/50 de +10% y 0% = +5% mensual",
      iq.mix_stats(pd.DataFrame({"IQLT": [10.0], "VIGI": [0.0]}),
                   50)["multiple"] == 1.05
      and iq.beta_to(pd.Series([1.64, -3.28]),
                     pd.Series([2.0, -4.0])) == 0.82)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

c = load("construction_summary.json")
check("construcción 2215,7 mil M, residencial -7,2% cuota 39%, PIB 4,76%",
      c["current"]["total_busd"] == 2215.7
      and c["current"]["res_yoy_pct"] == -7.2
      and c["current"]["res_share_pct"] == 39.0
      and c["current"]["res_share_max_pct"] == 56.8
      and c["current"]["gdp_share_pct"] == 4.76
      and c["current"]["asof"] == "2026-10-31"
      and c["current"]["bucket_now"] == "Caída (−10–0%)")
check("construcción coincide: corr inicios 0,683, desplome recesión 67,4%",
      c["current"]["corr_res_starts"] == 0.683
      and c["current"]["corr_forward_spy"] == 0.14
      and c["current"]["mortgage_pct"] == 7.2
      and c["buckets"][0]["recession_share_pct"] == 67.4
      and c["buckets"][0]["spy_fwd12_median_pct"] == 4.75
      and sum(b["months"] for b in c["buckets"]) == 380
      and c["scenario_grid"][-1]["bucket"] == "Boom (>10%)")

e = load("ecommerce_summary.json")
check("e-commerce cuota 17,9% máximo, +0,8 pp i.a., ventas +10,4%",
      e["current"]["share_pct"] == 17.9
      and e["current"]["share_percentile"] == 100.0
      and e["current"]["pp_yoy"] == 0.8
      and e["current"]["ecom_yoy_pct"] == 10.4
      and e["current"]["covid_jump_pp"] == 5.1
      and e["current"]["asof"] == "2026-09-30"
      and e["current"]["bucket_now"] == "Adopción (0,5–1 pp)")
check("e-commerce denominador: corr pp-minorista -0,353, salto SPY 18,33%",
      e["current"]["corr_pp_retail"] == -0.353
      and e["current"]["corr_forward_spy"] == 0.234
      and e["current"]["nonstore_share_pct"] == 17.0
      and e["buckets"][3]["spy_fwd4_median_pct"] == 18.33
      and e["buckets"][0]["quarters"] == 6
      and sum(b["quarters"] for b in e["buckets"]) == 99
      and e["scenario_grid"][-1]["bucket"] == "Salto (>1 pp)")

y = load("cybersecurity_summary.json")
check("CIBR 5,357x CAGR 15,96% vs HACK 13,96% vs QQQ 17,76% vs SPY 13,47%",
      y["current"]["cibr"]["multiple"] == 5.357
      and y["current"]["cibr"]["cagr_pct"] == 15.96
      and y["current"]["hack"]["cagr_pct"] == 13.96
      and y["current"]["qqq"]["cagr_pct"] == 17.76
      and y["current"]["spy"]["cagr_pct"] == 13.47
      and y["current"]["months"] == 136
      and y["current"]["start"] == "2015-07-07")
check("mismo nicho: corr 0,962, con IGV 0,823, betas 0,995/0,933",
      y["current"]["corr_cibr_hack"] == 0.962
      and y["current"]["corr_cibr_igv"] == 0.823
      and y["current"]["beta_cibr_spy"] == 0.995
      and y["current"]["beta_hack_spy"] == 0.933
      and y["current"]["cibr_capture"]["down_capture"] == 0.872
      and y["current"]["bug"]["cagr_pct"] == 17.33
      and y["scenario_grid"][3]["cagr_pct"] == 15.0
      and y["eras"][2]["hack_pct"] == 180.9)

q = load("intlquality_summary.json")
check("IQLT 2,517x CAGR 9,04% vs VIGI 8,21% vs VEA 9,18% vs SPY 14,45%",
      q["current"]["iqlt"]["multiple"] == 2.517
      and q["current"]["iqlt"]["cagr_pct"] == 9.04
      and q["current"]["vigi"]["cagr_pct"] == 8.21
      and q["current"]["vea"]["cagr_pct"] == 9.18
      and q["current"]["spy"]["cagr_pct"] == 14.45
      and q["current"]["months"] == 128
      and q["current"]["start"] == "2016-03-02")
check("entrega: crec. dist. 5,31%/6,74%, betas VEA 0,937/0,82, corr 0,959",
      q["current"]["iqlt_dist_growth_pct"] == 5.31
      and q["current"]["vigi_dist_growth_pct"] == 6.74
      and q["current"]["beta_iqlt_vea"] == 0.937
      and q["current"]["beta_vigi_vea"] == 0.82
      and q["current"]["corr_iqlt_vigi"] == 0.959
      and q["current"]["vigi_capture_vea"]["down_capture"] == 0.798
      and q["scenario_grid"][3]["cagr_pct"] == 8.65
      and q["eras"][2]["vea_pct"] == 63.3)

# notebooks ola 25
for nb_name in ("construccion_y_ecommerce.ipynb",
                "ciberseguridad_y_calidad_internacional.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 25: todo OK")
sys.exit(1 if FAIL else 0)
