#!/usr/bin/env python3
"""Tests ola 17: crédito al consumo, beneficios corporativos,
deuda emergente EMB/EMLC, bitcoin vol/correlación/recuperación.
Uso: .venv/bin/python tests/test_wave17.py"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk", "valuation"):
    sys.path.insert(0, str(ROOT / d))
import consumer_credit as cc
import corporate_profits as cp
import em_debt_currency as em
import crypto_vol_regimes as cv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético ---
check("cuota sintética: 26,06/100 = 26,06%",
      cc.share_pct(26.06, 100) == 26.06
      and cc.share_pct(1, 4) == 25.0)
check("buckets revolving: fronteras 0/5/10",
      cc.bucket_of(-1) == "Revolving <0% i.a."
      and cc.bucket_of(0) == "0–5%" and cc.bucket_of(5) == "5–10%"
      and cc.bucket_of(10) == "Revolving >10% i.a.")
check("cuota beneficio sintética: 4,026/33,228 = 12,12%",
      cp.profit_share(4026.156, 33228.451) == 12.12
      and cp.profit_share(1, 8) == 12.5)
check("buckets cuota: fronteras 6/8/10",
      cp.bucket_of(5) == "Cuota <6%" and cp.bucket_of(6) == "6–8%"
      and cp.bucket_of(8) == "8–10%"
      and cp.bucket_of(10) == "Cuota >10%")
check("beta sintética: activo = -1,1 × dólar",
      em.beta_to(pd.Series([-1.1, 2.2, -3.3, 4.4]),
                 pd.Series([1.0, -2.0, 3.0, -4.0])) == -1.1
      and em.implied_return(-1.105, 10) == -11.05
      and em.implied_return(-0.665, -10) == 6.65)
check("buckets dólar: fronteras -2/0/2",
      em.bucket_of(-3) == "Dólar <−2% en el mes"
      and em.bucket_of(-2) == "−2–0%" and em.bucket_of(0) == "0–2%"
      and em.bucket_of(2) == "Dólar >2% en el mes")
check("buckets vol BTC: fronteras 40/60/90",
      cv.bucket_of(30) == "Vol 90s <40%"
      and cv.bucket_of(40) == "40–60%"
      and cv.bucket_of(60) == "60–90%"
      and cv.bucket_of(90) == "Vol 90s >90%")
px = pd.Series([100.0, 50.0, 100.0, 80.0],
               index=pd.to_datetime(["2020-01-01", "2020-02-01",
                                     "2020-03-01", "2020-04-01"]))
eps = cv.drawdown_episodes(px)
check("episodios sintéticos: -50% recuperado y -20% abierto",
      eps[0]["depth_pct"] == -50.0 and eps[0]["recovered"]
      and eps[0]["recovery_date"] == "2020-03-01"
      and eps[1]["depth_pct"] == -20.0 and not eps[1]["recovered"]
      and eps[1]["recovery_date"] is None)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

c = load("consumercredit_summary.json")
check("crédito 5,224 billones; revolving 1,361 (+3,36% i.a.) al 2026-10",
      c["current"]["total_trn"] == 5.224
      and c["current"]["rev_trn"] == 1.361
      and c["current"]["rev_yoy_pct"] == 3.36
      and c["current"]["non_yoy_pct"] == 2.67
      and c["current"]["asof"] == "2026-10-31"
      and c["current"]["sum_residual_trn"] == 0.0)
check("crédito/ingreso 21,33% (máx. 25,72% 2015; 2019: 25,63%)",
      c["current"]["credit_to_dspi_pct"] == 21.33
      and c["current"]["ratio_max_pct"] == 25.72
      and c["current"]["ratio_2019_pct"] == 25.63
      and c["current"]["rev_share_pct"] == 26.06)
check("proxies 2024Q4: estudiantil 48,68% y auto 42,97% del no rev.",
      c["current"]["proxy_asof"] == "2024-10-01"
      and c["current"]["student_share_nonrev_pct"] == 48.68
      and c["current"]["auto_share_nonrev_pct"] == 42.97
      and c["current"]["student_2006_trn"] == 0.481)
check("morosidad tarjetas 2,62%; rezago máximo 10T corr. 0,558",
      c["current"]["card_delinq_pct"] == 2.62
      and c["current"]["card_delinq_max_pct"] == 4.85
      and c["current"]["best_lag_quarters"] == 10
      and c["current"]["best_lag_corr"] == 0.558
      and c["current"]["corr_rev_card_same"] == 0.078
      and sum(b["quarters"] for b in c["buckets"]) == 159
      and c["buckets"][3]["card_change_fwd4q_median_pp"] == 0.24
      and c["scenario_grid"][-1]["card_fwd4q_median_pct"] == 3.52)

p = load("corpprofits_summary.json")
check("cuota beneficio 12,12% máximo histórico (mediana 6,61%)",
      p["current"]["share_pct"] == 12.12
      and p["current"]["share_percentile"] == 100.0
      and p["current"]["share_median_pct"] == 6.61
      and p["current"]["share_1970_pct"] == 5.12
      and p["current"]["share_2019_pct"] == 10.08
      and p["current"]["asof"] == "2026-07-01")
check("CP 4,419 billones SAAR +23,08% i.a. vs PIB +6,02%",
      p["current"]["cp_trn"] == 4.419
      and p["current"]["cp_yoy_pct"] == 23.08
      and p["current"]["gdp_yoy_pct"] == 6.02
      and p["current"]["share_pre_gdp_pct"] == 13.37)
check("forward honesto: corr. cuota-SPY +4T 0,143; bucket >10% +15,99%",
      p["current"]["corr_share_spy_fwd4"] == 0.143
      and p["current"]["corr_share_change_fwd12"] == -0.208
      and sum(b["quarters"] for b in p["buckets"]) == 319
      and p["buckets"][3]["spy_fwd4q_median_pct"] == 15.99
      and p["buckets"][0]["spy_fwd4q_pct_positive"] == 33.3
      and p["scenario_grid"][-1]["share_change_fwd12q_median_pp"] == -0.13)

e = load("emdebt_summary.json")
check("EMB CAGR 3,76% vs EMLC 0,84% desde 2010-07 (196 meses)",
      e["current"]["emb"]["cagr_pct"] == 3.76
      and e["current"]["emlc"]["cagr_pct"] == 0.84
      and e["current"]["months"] == 196
      and e["current"]["start"] == "2010-07-23"
      and e["current"]["emlc_minus_emb_cagr_pp"] == -2.92)
check("beta dólar EMLC -1,105 (corr. -0,701) vs EMB -0,665",
      e["current"]["emlc"]["beta_uup"] == -1.105
      and e["current"]["emlc"]["corr_uup"] == -0.701
      and e["current"]["emb"]["beta_uup"] == -0.665
      and e["current"]["corr_emb_emlc"] == 0.808)
check("dólar >2% en el mes: EMLC mediano -2,45%, positivo 10%",
      e["buckets"][3]["emlc_median_pct"] == -2.45
      and e["buckets"][3]["emlc_pct_positive"] == 10.0
      and sum(b["months"] for b in e["buckets"]) == 196
      and e["scenario_grid"][-1]["emlc_implied_pct"] == -11.05
      and e["eras"][1]["emb_pct"] == -17.2)

v = load("cryptovol_summary.json")
check("BTC -62,4% vs ATH 2025-10-06; vol90 51,6%, corr90 QQQ 0,466",
      v["current"]["drawdown_now_pct"] == -62.4
      and v["current"]["ath_date"] == "2025-10-06"
      and v["current"]["vol90_pct"] == 51.6
      and v["current"]["corr90"] == 0.466
      and v["current"]["corr90_median"] == 0.187
      and v["current"]["asof"] == "2026-12-11")
check("vol >90% -> BTC +90s mediano -10,9%; vol <40% -> +28,4%",
      v["buckets"][3]["btc_fwd90_median_pct"] == -10.9
      and v["buckets"][0]["btc_fwd90_median_pct"] == 28.4
      and v["scenario_grid"][-1]["btc_fwd90_pct_positive"] == 43.0)
check("episodios: -83,0% tardó 1078 días; actual abierto -63,6%",
      v["episodes"][0]["depth_pct"] == -83.0
      and v["episodes"][0]["days_peak_to_recovery"] == 1078
      and v["episodes"][1]["days_peak_to_recovery"] == 847
      and v["episodes"][2]["depth_pct"] == -63.6
      and v["episodes"][2]["recovered"] is False
      and v["current"]["episodes_deeper_50"] == 5)

# notebooks ola 17
for nb_name in ("credito_consumo_y_beneficios.ipynb",
                "deuda_emergente_y_bitcoin.ipynb"):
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

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 17: todo OK")
sys.exit(1 if FAIL else 0)
