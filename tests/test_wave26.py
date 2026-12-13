#!/usr/bin/env python3
"""Tests ola 26: inventarios como contribución al PIB, cuota de
duraderos en el PCE, nube SKYY/WCLD, calidad/dividendo emergente
QEMM/DGRE. Uso: .venv/bin/python tests/test_wave26.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import inventory_gdp_contribution as iv
import pce_durables_share as du
import cloud_skyy_wcld as cl
import em_quality_dividend as eq

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("inventarios sintético: cuota 0,09% y buckets -0,5/0/0,5 pp",
      iv.contrib_share(22.2, 24665.2) == 0.09
      and iv.bucket_of(-0.51) == "Liquidación (<−0,5 pp)"
      and iv.bucket_of(-0.5) == "Freno (−0,5–0 pp)"
      and iv.bucket_of(0) == "Acumulación (0–0,5 pp)"
      and iv.bucket_of(0.5) == "Atracón (>0,5 pp)")
check("duraderos sintético: cuota 10,82% y buckets -5/0/5%",
      du.durables_share(2440.9, 22562.2) == 10.82
      and du.bucket_of(-5.01) == "Desplome (<−5%)"
      and du.bucket_of(-5) == "Caída (−5–0%)"
      and du.bucket_of(0) == "Crecimiento (0–5%)"
      and du.bucket_of(5) == "Boom (>5%)")
check("mezcla SKYY sintética: 50/50 de +10% y 0% = +5% mensual",
      cl.mix_stats(pd.DataFrame({"SKYY": [10.0], "WCLD": [0.0]}),
                   50)["multiple"] == 1.05
      and cl.beta_to(pd.Series([2.374, -4.748]),
                     pd.Series([2.0, -4.0])) == 1.187
      and cl.capture(pd.Series([11.91, -12.76]),
                     pd.Series([10.0, -10.0]))["up_capture"] == 1.191)
check("mezcla QEMM sintética: 50/50 de +10% y 0% = +5% mensual",
      eq.mix_stats(pd.DataFrame({"QEMM": [10.0], "DGRE": [0.0]}),
                   50)["multiple"] == 1.05
      and eq.beta_to(pd.Series([1.63, -3.26]),
                     pd.Series([2.0, -4.0])) == 0.815)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

i = load("inventorygdp_summary.json")
check("inventarios +0,1 pp (antes -0,3), flujo 26,2 mil M, ISRATIO 1,33",
      i["current"]["contrib_pp"] == 0.1
      and i["current"]["contrib_prev_pp"] == -0.3
      and i["current"]["cbi_busd"] == 26.2
      and i["current"]["cbic_busd"] == 22.2
      and i["current"]["isr"] == 1.33
      and i["current"]["asof"] == "2026-09-30"
      and i["current"]["bucket_now"] == "Acumulación (0–0,5 pp)")
check("inventarios aritmética: corr PIB 0,415, liquidación PIB +5,72%",
      i["current"]["corr_pp_gdp_growth"] == 0.415
      and i["current"]["corr_forward_spy"] == 0.079
      and i["current"]["liquidation_share_pct"] == 18.8
      and i["buckets"][0]["gdp_fwd4_median_pct"] == 5.72
      and i["buckets"][0]["spy_quarters"] == 6
      and sum(b["quarters"] for b in i["buckets"]) == 314
      and i["scenario_grid"][-1]["bucket"] == "Atracón (>0,5 pp)")

d = load("durables_summary.json")
check("duraderos cuota 10,82% p17,9, máx 16,38% 1986, real +4,01%",
      d["current"]["share_pct"] == 10.82
      and d["current"]["share_percentile"] == 17.9
      and d["current"]["share_max_pct"] == 16.38
      and d["current"]["dur_real_yoy_pct"] == 4.01
      and d["current"]["dur_busd"] == 2440.9
      and d["current"]["asof"] == "2026-10-31"
      and d["current"]["bucket_now"] == "Crecimiento (0–5%)")
check("duraderos ciclo: desplome SPY 29,5%, boom 0,27%, servicios 68,8%",
      d["current"]["corr_forward_spy"] == -0.106
      and d["current"]["serv_share_pct"] == 68.8
      and d["current"]["real_share_pct"] == 13.0
      and d["buckets"][0]["spy_fwd12_median_pct"] == 29.5
      and d["buckets"][3]["spy_fwd12_median_pct"] == 0.27
      and sum(b["months"] for b in d["buckets"]) == 787
      and d["scenario_grid"][-1]["bucket"] == "Boom (>5%)")

c = load("cloud_summary.json")
check("SKYY 2,658x CAGR 14,61% vs WCLD 8,27% vs QQQ 19,72% vs SPY 15,04%",
      c["current"]["skyy"]["multiple"] == 2.658
      and c["current"]["skyy"]["cagr_pct"] == 14.61
      and c["current"]["wcld"]["cagr_pct"] == 8.27
      and c["current"]["qqq"]["cagr_pct"] == 19.72
      and c["current"]["spy"]["cagr_pct"] == 15.04
      and c["current"]["months"] == 86
      and c["current"]["start"] == "2019-09-06")
check("mismo envoltorio: corr 0,903, con IGV 0,936, CIBR 0,851, betas 1,187/1,124",
      c["current"]["corr_skyy_wcld"] == 0.903
      and c["current"]["corr_skyy_igv"] == 0.936
      and c["current"]["corr_skyy_cibr"] == 0.851
      and c["current"]["beta_skyy_spy"] == 1.187
      and c["current"]["beta_wcld_spy"] == 1.124
      and c["current"]["wcld_dist_yield_pct"] == 0.0
      and c["current"]["skyy_own"]["cagr_pct"] == 14.68
      and c["scenario_grid"][3]["cagr_pct"] == 11.65
      and c["eras"][2]["skyy_pct"] == 131.2)

q = load("emquality_summary.json")
check("QEMM 1,805x CAGR 4,87% vs DGRE 4,97% vs EEM 4,85% vs SPY 13,06%",
      q["current"]["qemm"]["multiple"] == 1.805
      and q["current"]["qemm"]["cagr_pct"] == 4.87
      and q["current"]["dgre"]["cagr_pct"] == 4.97
      and q["current"]["eem"]["cagr_pct"] == 4.85
      and q["current"]["spy"]["cagr_pct"] == 13.06
      and q["current"]["months"] == 149
      and q["current"]["start"] == "2014-06-05")
check("entrega: yield 3,07%/1,61%, crec. dist. 13,74%/-2,06%, betas 0,815/0,952",
      q["current"]["qemm_dist_yield_pct"] == 3.07
      and q["current"]["dgre_dist_yield_pct"] == 1.61
      and q["current"]["qemm_dist_growth_pct"] == 13.74
      and q["current"]["dgre_dist_growth_pct"] == -2.06
      and q["current"]["beta_qemm_eem"] == 0.815
      and q["current"]["beta_dgre_eem"] == 0.952
      and q["current"]["corr_qemm_dgre"] == 0.952
      and q["scenario_grid"][3]["cagr_pct"] == 4.96
      and q["eras"][2]["dgre_pct"] == 68.3)

# notebooks ola 26
for nb_name in ("inventarios_pib_y_duraderos.ipynb",
                "nube_y_calidad_emergente.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 26: todo OK")
sys.exit(1 if FAIL else 0)
