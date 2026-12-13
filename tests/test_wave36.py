#!/usr/bin/env python3
"""Tests ola 36: detalle bienes PCE, equipo/IP, seguros
KIE/IAK, large cap IVV/VOO.
Uso: .venv/bin/python tests/test_wave36.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import pce_goods_detail as pg
import equipment_ip_investment as ei
import insurance_kie_iak as ins
import largecap_ivv_voo as lg

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("alimentos sintético: 1570,2/22338 = 7,03% y buckets",
      pg.share_pct(1570.2, 22338.0) == 7.03
      and pg.bucket_of(2.99) == "Vehículos <3% PCE"
      and pg.bucket_of(3) == "3–4%"
      and pg.bucket_of(4) == "4–5%"
      and pg.bucket_of(5) == "Vehículos >5% PCE")
check("IP sintético: 1932,7/3987,5 = 48,47% y buckets",
      ei.share_pct(1932.7, 3987.5) == 48.47
      and ei.bucket_of(24.99) == "IP <25% equipo+IP"
      and ei.bucket_of(25) == "25–40%"
      and ei.bucket_of(40) == "40–50%"
      and ei.bucket_of(50) == "IP >50% equipo+IP")
check("mezcla KIE sintética: 50/50 de +10% y 0% = +5% mensual",
      ins.mix_stats(pd.DataFrame({"KIE": [10.0], "IAK": [0.0]}),
                    50)["multiple"] == 1.05
      and ins.beta_to(pd.Series([2.19, -4.38]),
                      pd.Series([2.0, -4.0])) == 1.095
      and ins.FEES_PCT == {"KIE": 0.35, "IAK": 0.37})
check("mezcla IVV sintética: 50/50 de +10% y 0% = +5% mensual",
      lg.mix_stats(pd.DataFrame({"IVV": [10.0], "VOO": [0.0]}),
                   50)["multiple"] == 1.05
      and lg.beta_to(pd.Series([2.0, -4.0]),
                     pd.Series([2.0, -4.0])) == 1.0
      and lg.FEES_PCT == {"IVV": 0.03, "VOO": 0.03})

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

s = load("pcegoods_summary.json")
check("alimentos 7,03% mínimo p0,4, vehículos 3,58% p8,1, juntos 10,61% PCE",
      s["current"]["food_pce_pct"] == 7.03
      and s["current"]["food_percentile"] == 0.4
      and s["current"]["food_min_pct"] == 7.03
      and s["current"]["motor_pce_pct"] == 3.58
      and s["current"]["motor_percentile"] == 8.1
      and s["current"]["mf_pce_pct"] == 10.61
      and s["current"]["mf_goods_pct"] == 34.1
      and s["current"]["asof"] == "2026-09-30"
      and s["current"]["bucket_now"] == "3–4%")
check("bienes no anuncian: forward SPY -0,107, bucket <3% 1t, 267t",
      s["current"]["corr_forward_spy"] == -0.107
      and s["current"]["food_max_pct"] == 19.79
      and s["buckets"][0]["quarters"] == 1
      and s["buckets"][1]["spy_fwd4_median_pct"] == 15.64
      and sum(b["quarters"] for b in s["buckets"]) == 267
      and s["scenario_grid"][-1]["bucket"] == "Vehículos >5% PCE")

p = load("equipip_summary.json")
check("equipo 41,4% PNFI, IP 38,94%, estructuras 19,65%, IP 48,47% equipo+IP",
      p["current"]["equip_pnfi_pct"] == 41.4
      and p["current"]["ip_pnfi_pct"] == 38.94
      and p["current"]["struct_pnfi_pct"] == 19.65
      and p["current"]["ip_equipip_pct"] == 48.47
      and p["current"]["ratio_ip_equip"] == 0.941
      and p["current"]["ip_percentile"] == 91.8
      and p["current"]["equip_yoy_pct"] == 20.16
      and p["current"]["bucket_now"] == "40–50%")
check("IP cruzó en 2020, forward SPY 0,052, bucket <25% sin SPY, 315t",
      p["current"]["corr_forward_spy"] == 0.052
      and p["current"]["first_ip_above_equip"] == "2020-06-30"
      and p["current"]["ip_max_pct"] == 52.38
      and p["buckets"][0]["spy_fwd4_median_pct"] is None
      and p["buckets"][3]["recession_share_pct"] == 0.0
      and sum(b["quarters"] for b in p["buckets"]) == 315
      and p["scenario_grid"][-1]["bucket"] == "IP >50% equipo+IP")

c = load("insurance_summary.json")
check("KIE 5,458x CAGR 8,63% vs IAK 7,7% vs SPY 10,91% vs XLF 5,85%",
      c["current"]["kie"]["multiple"] == 5.458
      and c["current"]["kie"]["cagr_pct"] == 8.63
      and c["current"]["iak"]["cagr_pct"] == 7.7
      and c["current"]["spy"]["cagr_pct"] == 10.91
      and c["current"]["xlf"]["cagr_pct"] == 5.85
      and c["current"]["months"] == 246
      and c["current"]["start"] == "2006-05-05")
check("beta seguros: corr 0,981, betas SPY 1,095/1,039, KIE propio 5,305x",
      c["current"]["corr_kie_iak"] == 0.981
      and c["current"]["beta_kie_spy"] == 1.095
      and c["current"]["beta_iak_spy"] == 1.039
      and c["current"]["kie"]["max_dd_monthly_pct"] == -70.5
      and c["current"]["kie_own"]["multiple"] == 5.305
      and c["current"]["kie_own_start"] == "2005-11-15"
      and c["current"]["fees_pct"] == {"KIE": 0.35, "IAK": 0.37}
      and c["scenario_grid"][3]["cagr_pct"] == 8.19
      and c["eras"][1]["spy_pct"] == 266.1)

v = load("largecap_summary.json")
check("IVV 8,524x CAGR 14,17% vs VOO 14,18% vs SPY 14,16%, comisiones 0,03",
      v["current"]["ivv"]["multiple"] == 8.524
      and v["current"]["ivv"]["cagr_pct"] == 14.17
      and v["current"]["voo"]["cagr_pct"] == 14.18
      and v["current"]["spy"]["cagr_pct"] == 14.16
      and v["current"]["months"] == 194
      and v["current"]["start"] == "2010-09-09"
      and v["current"]["fees_pct"] == {"IVV": 0.03, "VOO": 0.03})
check("large = mismo índice: corr 1,0, betas 1,0/1,001, vol dif. 0,326%",
      v["current"]["corr_ivv_voo"] == 1.0
      and v["current"]["beta_ivv_spy"] == 1.0
      and v["current"]["beta_voo_spy"] == 1.001
      and v["current"]["tracking_te_pct"] == 0.326
      and v["current"]["ivv_win_months_pct"] == 45.4
      and v["current"]["ivv_dist_growth_pct"] == 7.88
      and v["current"]["voo_dist_growth_pct"] == 7.28
      and v["scenario_grid"][3]["cagr_pct"] == 14.18
      and v["eras"][0]["ivv_pct"] == 96.9)

# notebooks ola 36
for nb_name in ("bienes_pce_y_equipo_ip.ipynb",
                "seguros_y_largecap.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 36: todo OK")
sys.exit(1 if FAIL else 0)
