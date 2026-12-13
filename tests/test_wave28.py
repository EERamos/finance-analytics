#!/usr/bin/env python3
"""Tests ola 28: margen corporativo sobre valor añadido,
inversión empresarial equipo/PIB, genómica ARKG/IDNA, mid cap
calidad/dividendo XMHQ/DON. Uso: .venv/bin/python tests/test_wave28.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import corporate_margin_valueadded as cm
import business_investment_equipment as bi
import genomics_arkg_idna as gn
import midcap_quality_dividend as mq

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("margen sintético: 2622,329/17248,526 = 15,20% y buckets 8/11/13%",
      cm.margin_pct(2622.329, 17248.526) == 15.2
      and cm.bucket_of(7.99) == "Margen <8%"
      and cm.bucket_of(8) == "8–11%"
      and cm.bucket_of(11) == "11–13%"
      and cm.bucket_of(13) == "Margen >13%")
check("equipo sintético: 2054,77/33056,203 = 6,22% y buckets 5/6/7%",
      bi.share_pct(2054.77, 33056.203) == 6.22
      and bi.bucket_of(4.99) == "Equipo <5% PIB"
      and bi.bucket_of(5) == "5–6%"
      and bi.bucket_of(6) == "6–7%"
      and bi.bucket_of(7) == "Equipo >7% PIB")
check("mezcla ARKG sintética: 50/50 de +10% y 0% = +5% mensual",
      gn.mix_stats(pd.DataFrame({"ARKG": [10.0], "IDNA": [0.0]}),
                   50)["multiple"] == 1.05
      and gn.beta_to(pd.Series([2.512, -5.024]),
                     pd.Series([2.0, -4.0])) == 1.256
      and gn.capture(pd.Series([12.34, -13.2]),
                     pd.Series([10.0, -10.0]))["down_capture"] == 1.32)
check("mezcla XMHQ sintética: 50/50 de +10% y 0% = +5% mensual",
      mq.mix_stats(pd.DataFrame({"XMHQ": [10.0], "DON": [0.0]}),
                   50)["multiple"] == 1.05
      and mq.beta_to(pd.Series([1.848, -3.696]),
                     pd.Series([2.0, -4.0])) == 0.924)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

m = load("corpmargin_summary.json")
check("margen 15,2% VA p99,7, máx 15,49% 2021, compensación 53,96%",
      m["current"]["margin_after_pct"] == 15.2
      and m["current"]["margin_percentile"] == 99.7
      and m["current"]["margin_max_pct"] == 15.49
      and m["current"]["comp_share_pct"] == 53.96
      and m["current"]["margin_pre_pct"] == 19.6
      and m["current"]["share_gdi_pct"] == 12.12
      and m["current"]["asof"] == "2026-09-30"
      and m["current"]["bucket_now"] == "Margen >13%")
check("margen no anuncia: corr comp -0,832, forward SPY 0,244, buckets 314t",
      m["current"]["corr_margin_comp"] == -0.832
      and m["current"]["corr_forward_spy"] == 0.244
      and m["current"]["corr_forward_gdp"] == 0.034
      and m["buckets"][3]["quarters"] == 19
      and m["buckets"][3]["recession_share_pct"] == 0.0
      and sum(b["quarters"] for b in m["buckets"]) == 314
      and m["scenario_grid"][-1]["bucket"] == "Margen >13%")

b = load("bizinvest_summary.json")
check("PNFI 15,01% PIB p99,4, equipo 6,22% p57,1, IP 5,85% récord",
      b["current"]["pnfi_share_pct"] == 15.01
      and b["current"]["pnfi_percentile"] == 99.4
      and b["current"]["equip_share_pct"] == 6.22
      and b["current"]["equip_percentile"] == 57.1
      and b["current"]["ip_share_pct"] == 5.85
      and b["current"]["ip_percentile"] == 100.0
      and b["current"]["equip_max_pct"] == 8.05
      and b["current"]["bucket_now"] == "6–7%")
check("equipo real +14,29%, forward SPY -0,138, bucket >7% recesión 41,7%",
      b["current"]["equip_real_yoy_pct"] == 14.29
      and b["current"]["corr_forward_spy"] == -0.138
      and b["buckets"][3]["recession_share_pct"] == 41.7
      and sum(x["quarters"] for x in b["buckets"]) == 314
      and b["scenario_grid"][-1]["bucket"] == "Equipo >7% PIB")

g = load("genomics_summary.json")
check("ARKG 1,318x CAGR 3,8% vs IDNA 6,51% vs XBI 8,59% vs SPY 14,76%",
      g["current"]["arkg"]["multiple"] == 1.318
      and g["current"]["arkg"]["cagr_pct"] == 3.8
      and g["current"]["idna"]["cagr_pct"] == 6.51
      and g["current"]["xbi"]["cagr_pct"] == 8.59
      and g["current"]["ibb"]["cagr_pct"] == 10.22
      and g["current"]["spy"]["cagr_pct"] == 14.76
      and g["current"]["months"] == 89
      and g["current"]["start"] == "2019-06-14")
check("mismo beta biotech: corr 0,848, betas XBI 1,256/0,846, DD -79,5%",
      g["current"]["corr_arkg_idna"] == 0.848
      and g["current"]["beta_arkg_xbi"] == 1.256
      and g["current"]["beta_idna_xbi"] == 0.846
      and g["current"]["arkg"]["max_dd_monthly_pct"] == -79.5
      and g["current"]["arkg_own"]["cagr_pct"] == 7.28
      and g["current"]["arkg_dist_growth_pct"] == -100.0
      and g["scenario_grid"][3]["cagr_pct"] == 5.84
      and g["eras"][2]["idna_pct"] == 88.4)

q = load("midcapquality_summary.json")
check("XMHQ 5,87x CAGR 9,29% vs DON 8,66% vs IJH 9,43% vs SPY 10,59%",
      q["current"]["xmhq"]["multiple"] == 5.87
      and q["current"]["xmhq"]["cagr_pct"] == 9.29
      and q["current"]["don"]["cagr_pct"] == 8.66
      and q["current"]["ijh"]["cagr_pct"] == 9.43
      and q["current"]["spy"]["cagr_pct"] == 10.59
      and q["current"]["months"] == 239
      and q["current"]["start"] == "2006-12-01")
check("yield mid: 0,57%/2,51%, crec. dist. 7,9%/6,93%, betas 0,924/0,955",
      q["current"]["xmhq_dist_yield_pct"] == 0.57
      and q["current"]["don_dist_yield_pct"] == 2.51
      and q["current"]["xmhq_dist_growth_pct"] == 7.9
      and q["current"]["don_dist_growth_pct"] == 6.93
      and q["current"]["beta_xmhq_ijh"] == 0.924
      and q["current"]["beta_don_ijh"] == 0.955
      and q["current"]["corr_xmhq_don"] == 0.907
      and q["scenario_grid"][3]["cagr_pct"] == 9.06
      and q["eras"][0]["xmhq_pct"] == -20.3)

# notebooks ola 28
for nb_name in ("margen_e_inversion_empresarial.ipynb",
                "genomica_y_midcap_calidad.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 28: todo OK")
sys.exit(1 if FAIL else 0)
