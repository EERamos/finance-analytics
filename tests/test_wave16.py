#!/usr/bin/env python3
"""Tests ola 16: productividad/coste laboral, dinero/liquidez,
asequibilidad vivienda, rendimientos internacionales DE/JP.
Uso: .venv/bin/python tests/test_wave16.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import productivity_unit_labor as pr
import money_liquidity as lq
import housing_affordability as af
import international_yields as iy

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("identidad ULC: compensación 4,4 − productividad 2,0 = 2,4",
      pr.implied_ulc(4.4, 2.0) == 2.4
      and pr.implied_ulc(4.4, 4.4) == 0.0)
check("buckets ULC: fronteras 0/2/4",
      pr.bucket_of(-1) == "ULC <0%" and pr.bucket_of(0) == "0–2%"
      and pr.bucket_of(2) == "2–4%"
      and pr.bucket_of(4) == "ULC >4%")
check("buckets balance Fed: fronteras −5/0/10 (QT/QE por signo)",
      lq.bucket_of(-6) == "Balance <−5% i.a. (QT)"
      and lq.bucket_of(-5) == "−5–0% i.a."
      and lq.bucket_of(0) == "0–10% i.a."
      and lq.bucket_of(10) == "Balance >10% i.a. (QE)")
wk = pd.Series([1.0, 2.0, 3.0, 4.0],
               index=pd.to_datetime(["2026-01-07", "2026-01-28",
                                     "2026-02-04", "2026-02-25"]))
check("mensual último dato: semanal -> fin de mes",
      list(lq.monthly_last(wk)) == [2.0, 4.0])
check("precio/ingreso sintético: 400k/80k = 5 años",
      af.price_income(400_000, 80_000) == 5.0)
check("buckets brecha alquiler−OER: fronteras −1/0/1",
      af.bucket_of(-2) == "Brecha <−1 pp"
      and af.bucket_of(-1) == "−1–0 pp"
      and af.bucket_of(0) == "0–1 pp"
      and af.bucket_of(1) == "Brecha >1 pp")
check("cubierto sintético: 3,4 + (4,1 − 2,6) = 4,9",
      iy.hedged_yield(3.4, 4.1, 2.6) == 4.9
      and iy.hedged_yield(2.8, 4.1, 4.1) == 2.8)
check("buckets diferencial DE/JP: fronteras",
      iy.bucket_of(-0.5, "DE") == "Diferencial <0 pp"
      and iy.bucket_of(2, "DE") == "Diferencial >2 pp"
      and iy.bucket_of(0.5, "JP") == "Diferencial <1 pp"
      and iy.bucket_of(3, "JP") == "Diferencial >3 pp")

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

p = load("productivity_summary.json")
check("productividad +2,39% i.a. 2026Q3, ULC +1,77%, comp. real +0,73%",
      p["current"]["productivity_yoy_pct"] == 2.39
      and p["current"]["asof"] == "2026-07-01"
      and p["current"]["ulc_yoy_pct"] == 1.77
      and p["current"]["real_comp_yoy_pct"] == 0.73
      and p["current"]["productivity_cagr_5y_pct"] == 1.92)
check("brecha comp./productividad 58,5 (1973: 94,4; 2019: 63,6)",
      p["current"]["gap_ratio_now"] == 58.5
      and p["current"]["gap_ratio_1973"] == 94.4
      and p["current"]["gap_ratio_2019"] == 63.6
      and p["current"]["prod_multiple_since_start"] == 5.5
      and p["current"]["comp_multiple_since_start"] == 3.21)
check("ULC-IPC coincide, no adelanta: corr 0,811 en rezago 0",
      p["current"]["corr_ulc_cpi_same"] == 0.811
      and p["current"]["best_lag_quarters"] == 0
      and p["current"]["common_quarters"] == 314
      and sum(b["quarters"] for b in p["buckets"]) == 314
      and p["buckets"][3]["cpi_fwd4q_median_pct"] == 5.6
      and p["scenario_grid"][-1]["implied_ulc_pct"] == 0.4)

l = load("liquidity_summary.json")
check("M2 +5,89% i.a. 2026-10; máx +26,8% 2021-02, mín −4,7% 2023-04",
      l["current"]["m2_yoy_pct"] == 5.89
      and l["current"]["m2_asof"] == "2026-10-31"
      and l["current"]["m2_yoy_max_pct"] == 26.8
      and l["current"]["m2_yoy_min_pct"] == -4.7
      and l["current"]["m2_trn"] == 23.53)
check("balance Fed 6,74 billones, −24,6% vs pico; ON RRP casi vacío",
      l["current"]["walcl_trn"] == 6.74
      and l["current"]["walcl_asof"] == "2026-12-09"
      and l["current"]["walcl_vs_peak_pct"] == -24.6
      and l["current"]["reserves_trn"] == 2.99
      and l["current"]["onrrp_busd"] == 0.38)
check("liquidez coincide, no adelanta: corr M2 fwd −0,084; QT no castiga",
      l["current"]["corr_m2_spy_fwd12"] == -0.084
      and l["current"]["corr_walcl_spy_same_12m"] == -0.429
      and l["buckets"][0]["spy_fwd12_median_pct"] == 16.81
      and l["m2_buckets"][3]["spy_fwd12_median_pct"] == 6.57
      and l["m2_buckets"][0]["months"] == 15)

a = load("affordability_summary.json")
check("precio/ingreso 4,75 años 2025 pct 59,5; máx 5,85 en 2022",
      a["current"]["ratio"] == 4.75
      and a["current"]["ratio_year"] == 2025
      and a["current"]["ratio_percentile"] == 59.5
      and a["current"]["ratio_max"] == 5.85
      and a["current"]["ratio_2006"] == 5.29
      and a["current"]["price_median_usd"] == 415400)
check("Case-Shiller +2,1% vs ingreso +5,51%; real +7,8% sobre pico 2006",
      a["current"]["cs_yoy_pct"] == 2.1
      and a["current"]["dspi_yoy_pct"] == 5.51
      and a["current"]["cs_vs_income_gap_pp"] == -3.41
      and a["current"]["cs_real_vs_2006_peak_pct"] == 7.8)
check("alquiler +3,03% vs OER +3,54%; rezago máximo contemporáneo",
      a["current"]["rent_yoy_pct"] == 3.03
      and a["current"]["oer_yoy_pct"] == 3.54
      and a["current"]["gap_pp"] == -0.51
      and a["current"]["best_lag_months"] == 0
      and a["current"]["corr_rent_oer_same"] == 0.89
      and sum(b["months"] for b in a["buckets"]) == 513
      and a["scenario_grid"][0]["new_ratio"] == 3.6)

i = load("intlyields_summary.json")
check("10a US 5,13 / DE 3,42 / JP 2,75 al 2026-10; dif. 1,71 y 2,38 pp",
      i["current"]["us"]["current"] == 5.13
      and i["current"]["de"]["current"] == 3.42
      and i["current"]["jp"]["current"] == 2.75
      and i["current"]["diff_de"]["current"] == 1.71
      and i["current"]["diff_jp"]["current"] == 2.38
      and i["current"]["diff_de"]["percentile"] == 75.9)
check("cubierto: Bund ≈4,90% (−0,23 pp vs Treasury), JGB ≈5,31%",
      i["current"]["hedge_de"]["hedged_yield_pct"] == 4.9
      and i["current"]["hedge_de"]["hedged_vs_us_pp"] == -0.23
      and i["current"]["hedge_de"]["hedge_pickup_pp"] == 1.49
      and i["current"]["hedge_jp"]["hedged_yield_pct"] == 5.31
      and i["current"]["hedge_jp"]["asof"] == "2026-09-30")
check("diferencial ancho tiende a cerrarse; comovimiento DE-US 0,601",
      i["buckets_de"][3]["diff_change_fwd12_median_pp"] == -0.43
      and i["buckets_jp"][3]["diff_change_fwd12_median_pp"] == -0.3
      and i["current"]["corr_change12_de_us"] == 0.601
      and i["current"]["pct_months_jp_negative"] == 5.3
      and i["scenario_grid"][-1]["de_hedged_yield_pct"] == 7.42)

# notebooks ola 16
for nb_name in ("productividad_y_liquidez.ipynb",
                "asequibilidad_y_rendimientos.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 16: todo OK")
sys.exit(1 if FAIL else 0)
