#!/usr/bin/env python3
"""Tests ola 40: vivienda PCE propietario/inquilino,
estructuras energía/minería, madera WOOD/CUT,
shareholder yield SYLD/FYLD.
Uso: .venv/bin/python tests/test_wave40.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_housing_detail as pr
import structures_power_mining as es
import timber_wood_cut as rb
import shareholder_yield_syld_fyld as dv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("vivienda sintético: 2521,9/3814,0 = 66,12% y buckets",
      pr.share_pct(2521.9, 3814.0) == 66.12
      and pr.bucket_of(59.99) == "Propietario <60% prop.+inq."
      and pr.bucket_of(60) == "60–70%"
      and pr.bucket_of(70) == "70–75%"
      and pr.bucket_of(75) == "Propietario >75% prop.+inq.")
check("estructuras sintético: 195,1/975,3 = 20,00% y buckets",
      es.share_pct(195.1, 975.3) == 20.0
      and es.bucket_of(49.99) == "Energía <50% energía+minería"
      and es.bucket_of(50) == "50–60%"
      and es.bucket_of(60) == "60–70%"
      and es.bucket_of(70) == "Energía >70% energía+minería")
check("mezcla WOOD sintética: 50/50 de +10% y 0% = +5% mensual",
      rb.mix_stats(pd.DataFrame({"WOOD": [10.0], "CUT": [0.0]}),
                   50)["multiple"] == 1.05
      and rb.beta_to(pd.Series([2.31, -4.62]),
                     pd.Series([2.0, -4.0])) == 1.155
      and rb.FEES_PCT == {"WOOD": 0.39, "CUT": 0.76})
check("mezcla SYLD sintética: 50/50 de +10% y 0% = +5% mensual",
      dv.mix_stats(pd.DataFrame({"SYLD": [10.0], "FYLD": [0.0]}),
                   50)["multiple"] == 1.05
      and dv.beta_to(pd.Series([2.21, -4.42]),
                     pd.Series([2.0, -4.0])) == 1.105
      and dv.FEES_PCT == {"SYLD": 0.59, "FYLD": 0.59})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcehousing_summary.json")
check("propietario 66,12% total, inquilino 20,23%, suministros 12,79%",
      s["current"]["owner_total_pct"] == 66.12
      and s["current"]["tenant_total_pct"] == 20.23
      and s["current"]["util_total_pct"] == 12.79
      and s["current"]["owner_ownertenant_pct"] == 76.57
      and s["current"]["ratio_owner_tenant"] == 3.268
      and s["current"]["owner_percentile"] == 83.5
      and s["current"]["total_pce_pct"] == 18.27
      and s["current"]["parts_sum_bn"] == s["current"]["total_bn"]
      and s["current"]["asof"] == "2025"
      and s["current"]["bucket_now"] == "Propietario >75% prop.+inq.")
check("vivienda anual no anuncia: forward SPY −0,29, buckets <70% sin SPY",
      s["current"]["corr_forward_spy"] == -0.29
      and s["current"]["owner_max_pct"] == 78.88
      and s["current"]["owner_max_year"] == 2006
      and s["current"]["elec_util_pct"] == 55.35
      and s["buckets"][0]["spy_fwd1_median_pct"] is None
      and s["buckets"][1]["spy_fwd1_median_pct"] is None
      and s["buckets"][3]["spy_fwd1_median_pct"] == 15.45
      and sum(b["years"] for b in s["buckets"]) == 96)

p = load("structpower_summary.json")
check("estructuras: energía 20,01%, minería 11,89%, comercial 33,00%",
      p["current"]["power_struct_pct"] == 20.01
      and p["current"]["mining_struct_pct"] == 11.89
      and p["current"]["comm_struct_pct"] == 33.0
      and p["current"]["manuf_struct_pct"] == 17.16
      and p["current"]["power_powermining_pct"] == 62.72
      and p["current"]["ratio_power_mining"] == 1.682
      and p["current"]["parts_sum_bn"] == p["current"]["struct_bn"]
      and p["current"]["bucket_now"] == "60–70%")
check("minería +21,67% i.a., energía +8,94%, forward SPY 0,058",
      p["current"]["mining_yoy_pct"] == 21.67
      and p["current"]["power_yoy_pct"] == 8.94
      and p["current"]["corr_forward_spy"] == 0.058
      and p["current"]["power_min_pct"] == 33.94
      and p["current"]["mining_max_struct_pct"] == 32.56
      and p["buckets"][2]["spy_fwd4_median_pct"] == 17.52
      and sum(b["quarters"] for b in p["buckets"]) == 271)

c = load("timber_summary.json")
check("WOOD 1,881x CAGR 3,49% vs CUT 4,33% vs SPY 11,94% vs XLB 7,34%",
      c["current"]["wood"]["multiple"] == 1.881
      and c["current"]["wood"]["cagr_pct"] == 3.49
      and c["current"]["cut"]["cagr_pct"] == 4.33
      and c["current"]["spy"]["cagr_pct"] == 11.94
      and c["current"]["xlb"]["cagr_pct"] == 7.34
      and c["current"]["months"] == 221
      and c["current"]["start"] == "2008-06-25")
check("madera: corr 0,956, betas SPY 1,155/1,169, CUT propio DD −64,2%",
      c["current"]["corr_wood_cut"] == 0.956
      and c["current"]["beta_wood_spy"] == 1.155
      and c["current"]["beta_cut_spy"] == 1.169
      and c["current"]["wood"]["max_dd_monthly_pct"] == -56.9
      and c["current"]["cut_own"]["max_dd_monthly_pct"] == -64.2
      and c["current"]["cut_own_start"] == "2007-11-09"
      and c["current"]["fees_pct"] == {"WOOD": 0.39, "CUT": 0.76}
      and c["scenario_grid"][3]["cagr_pct"] == 3.97
      and c["eras"][0]["spy_pct"] == 22.8)

v = load("shareholderyield_summary.json")
check("SYLD 3,454x CAGR 10,07% vs FYLD 7,63% vs SPY 13,11%, sin GFC",
      v["current"]["syld"]["multiple"] == 3.454
      and v["current"]["syld"]["cagr_pct"] == 10.07
      and v["current"]["fyld"]["cagr_pct"] == 7.63
      and v["current"]["spy"]["cagr_pct"] == 13.11
      and v["current"]["efa"]["cagr_pct"] == 6.21
      and v["current"]["months"] == 155
      and v["current"]["start"] == "2013-12-03"
      and v["current"]["fees_pct"] == {"SYLD": 0.59, "FYLD": 0.59})
check("shareholder yield: corr 0,799, betas 1,105/0,819, yield FYLD mayor",
      v["current"]["corr_syld_fyld"] == 0.799
      and v["current"]["beta_syld_spy"] == 1.105
      and v["current"]["beta_fyld_spy"] == 0.819
      and v["current"]["syld"]["vol_pct"] == 20.26
      and v["current"]["fyld"]["vol_pct"] == 16.1
      and v["current"]["syld_dist_yield_pct"] == 1.84
      and v["current"]["fyld_dist_yield_pct"] == 3.06
      and v["current"]["syld_dist_growth_pct"] == 10.99
      and v["scenario_grid"][3]["cagr_pct"] == 9.03
      and v["eras"][0]["syld_pct"] == 41.2)

# notebooks ola 40
for nb_name in ("vivienda_pce_y_estructuras_energia.ipynb",
                "madera_y_shareholder_yield.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 40: todo OK")
sys.exit(1 if FAIL else 0)
