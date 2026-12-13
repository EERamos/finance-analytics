#!/usr/bin/env python3
"""Tests ola 21: ventas grupo de control vs PCE, confianza
empresarial Filadelfia/Empire State (sin NFIB), XLU como proxy de
bono, dividendo internacional VYMI vs VXUS.
Uso: .venv/bin/python tests/test_wave21.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import retail_control_pce as rp
import business_confidence_proxy as bc
import utilities_bond_proxy as ut
import intl_dividend_yield_trap as iy

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("grupo de control sintético y buckets 0/3/6",
      rp.control_group(653943, 139228, 67581, 43959) == 403175.0
      and rp.bucket_of(-0.1) == "Contracción (<0%)"
      and rp.bucket_of(0) == "Débil (0–3%)"
      and rp.bucket_of(3) == "Normal (3–6%)"
      and rp.bucket_of(6) == "Fuerte (>6%)")
check("buckets confianza: fronteras -10/0/15 y media difusión",
      bc.bucket_of(-10.1) == "Contracción (<−10)"
      and bc.bucket_of(-10) == "Floja (−10 a 0)"
      and bc.bucket_of(0) == "Expansión (0–15)"
      and bc.bucket_of(15) == "Fuerte (>15)"
      and bc.diffusion_avg(6.3, 7.8) == 7.0)
check("beta sintética XLU: retorno = -3 x Δ10a",
      ut.slope_to(pd.Series([-3.0, 6.0, -9.0, 12.0]),
                  pd.Series([1.0, -2.0, 3.0, -4.0])) == -3.0
      and ut.implied_return(-2.755, 1) == -2.75
      and ut.implied_return(-5.207, -0.5) == 2.6
      and ut.bucket_of(-0.3) == "10a cae >0,25 pp"
      and ut.bucket_of(0.3) == "10a sube >0,25 pp")
check("mezcla VYMI sintética: 50/50 de +10% y 0% = +5% mensual",
      iy.mix_stats(pd.DataFrame({"VYMI": [10.0], "VXUS": [0.0]}),
                   50)["multiple"] == 1.05
      and iy.beta_to(pd.Series([2.0, -4.0]),
                     pd.Series([1.0, -2.0])) == 2.0)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

r = load("retailpce_summary.json")
check("control 403,2 mil M, +7,62% 3m anualizado, +5,52% i.a.",
      r["current"]["control_bn"] == 403.2
      and r["current"]["control_3m_ann_pct"] == 7.62
      and r["current"]["control_yoy_pct"] == 5.52
      and r["current"]["asof"] == "2026-09-30"
      and r["current"]["pce_yoy_pct"] == 6.44
      and r["current"]["pce_real_yoy_pct"] == 2.5
      and r["current"]["services_share_pct"] == 68.8)
check("régimen control ordena recesión, no PCE siguiente",
      r["buckets"][0]["recession_share_pct"] == 36.1
      and r["buckets"][3]["recession_share_pct"] == 5.1
      and r["buckets"][0]["pce_real_fwd3_median_pct"] == 2.65
      and sum(b["months"] for b in r["buckets"]) == 409
      and r["current"]["corr_ctrl3_pce_fwd3"] == 0.03
      and r["components"][2]["yoy_pct"] == 27.23
      and r["scenario_grid"][-1]["bucket"] == "Fuerte (>6%)")

b = load("bizconf_summary.json")
check("Filadelfia 6,3 (percentil 39,7), Empire 7,8, OCDE terminó 2024",
      b["current"]["philly"] == 6.3
      and b["current"]["philly_percentile"] == 39.7
      and b["current"]["empire"] == 7.8
      and b["current"]["avg_diffusion"] == 7.0
      and b["current"]["oecd_asof"] == "2024-01-31"
      and b["current"]["corr_philly_empire"] == 0.695)
check("buckets confianza monótonos en actividad y recesión",
      b["buckets"][0]["indpro_fwd6_median_pct"] == 0.22
      and b["buckets"][3]["indpro_fwd6_median_pct"] == 3.54
      and b["buckets"][0]["recession_share_pct"] == 58.7
      and b["buckets"][3]["recession_share_pct"] == 3.3
      and b["buckets"][0]["spy_fwd6_median_pct"] == 10.06
      and sum(x["months"] for x in b["buckets"]) == 695
      and b["scenario_grid"][4]["bucket"] == "Expansión (0–15)")

u = load("utilities_summary.json")
check("XLU 9,766x CAGR 9,82% vs SPY 12,488x 10,93% desde 2002-07",
      u["current"]["xlu"]["multiple"] == 9.766
      and u["current"]["xlu"]["cagr_pct"] == 9.82
      and u["current"]["spy"]["multiple"] == 12.488
      and u["current"]["months"] == 292
      and u["current"]["start"] == "2002-07-30"
      and u["current"]["y10_pct"] == 4.97)
check("beta XLU -2,755 %/pp, rodante -5,207, TLT -12,691",
      u["current"]["beta_xlu_10"] == -2.755
      and u["current"]["beta_roll36"] == -5.207
      and u["current"]["beta_tlt_10"] == -12.691
      and u["current"]["beta_spy_10"] == 1.587
      and u["buckets"][0]["xlu_win_spy_pct"] == 72.0
      and sum(x["months"] for x in u["buckets"]) == 292
      and u["eras"][3]["beta_xlu_10"] == -7.297
      and u["scenario_grid"][-1]["xlu_implied_beta_pct"] == -2.75)

v = load("intlyield_summary.json")
check("VYMI 2,812x CAGR 10,18% vs VXUS 2,429x 8,67% desde 2016-03",
      v["current"]["vymi"]["multiple"] == 2.812
      and v["current"]["vymi"]["cagr_pct"] == 10.18
      and v["current"]["vxus"]["multiple"] == 2.429
      and v["current"]["vxus"]["cagr_pct"] == 8.67
      and v["current"]["months"] == 128
      and v["current"]["start"] == "2016-03-02")
check("sin trampa de yield: precio acompaña, distribución crece",
      v["current"]["vymi_dist_yield_pct"] == 3.87
      and v["current"]["vxus_dist_yield_pct"] == 2.54
      and v["current"]["vymi_price_multiple"] == 1.827
      and v["current"]["vxus_price_multiple"] == 1.783
      and v["current"]["vymi_dist_growth_pct"] == 5.57
      and v["current"]["excess36_pct"] == 12.14
      and v["current"]["beta_vxus"] == 0.95
      and v["scenario_grid"][5]["cagr_pct"] == 9.45
      and v["eras"][2]["vymi_pct"] == 81.1)

# notebooks ola 21
for nb_name in ("ventas_pce_y_confianza.ipynb",
                "utilities_y_dividendo_internacional.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 21: todo OK")
sys.exit(1 if FAIL else 0)
