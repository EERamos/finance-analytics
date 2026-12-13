#!/usr/bin/env python3
"""Tests ola 10: inflación, dólar, prima vol, convexidad/inmunización.
Uso: .venv/bin/python tests/test_wave10.py"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for d in ("strategies", "macro", "risk"):
    sys.path.insert(0, str(ROOT / d))
import inflation_regimes as infl
import dollar_regimes as dxy
import vol_premium_deep as vrp
import bond_convexity_immunization as conv

FAIL = []
def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

# --- sintético: regímenes y escenarios ---
check("régimen inflación: fronteras 2/4/6",
      infl.regime_of(1.9) == "Baja <2%" and infl.regime_of(2.0).startswith("Moderada")
      and infl.regime_of(5.9).startswith("Alta")
      and infl.regime_of(6.0).startswith("Muy alta"))
check("régimen dólar: fronteras ±5",
      dxy.regime_of(-5.1).startswith("Dólar débil")
      and dxy.regime_of(0).startswith("Estable")
      and dxy.regime_of(5.0).startswith("Dólar fuerte"))
check("Fisher inflación: exacto (1+n)/(1+i)-1",
      abs(infl.fisher_real(2.3, 4.0) - (-1.635)) < 0.001
      and abs(infl.fisher_real(2.3, 0.0) - 2.3) < 1e-12)
check("impacto beta dólar lineal",
      dxy.beta_impact_pct(-1.775, 10) == -17.75
      and dxy.beta_impact_pct(-1.775, -10) == 17.75)
check("prima varianza = VIX²−RV², cero en equilibrio",
      vrp.variance_premium(20, 20) == 0
      and vrp.variance_premium(20, 10) == 300
      and vrp.variance_premium(20, 30) == -500)
grid = vrp.scenario_grid(23.25)
check("rejilla VRP decreciente en RV supuesta",
      all(a["premium_vol_pp"] > b["premium_vol_pp"]
          for a, b in zip(grid, grid[1:])))

# --- sintético: bonos e inmunización ---
check("bono par cotiza a 100",
      abs(conv.bond_price(100, 4.93, 10, 4.93) - 100) < 1e-9)
check("cero: duración Macaulay = plazo, convexidad > 0",
      abs(conv.macaulay_duration(100, 0, 10, 5.0) - 10) < 1e-9
      and conv.convexity(100, 0, 10, 5.0) > 90)
md30 = conv.modified_duration(100, 5.3, 30, 5.3)
cx30 = conv.convexity(100, 5.3, 30, 5.3)
exact = (conv.bond_price(100, 5.3, 30, 7.3) / 100 - 1) * 100
check("convexidad acerca la aproximación al exacto (+200 pb, 30a)",
      abs(conv.approx_change_pct(md30, cx30, 200, True) - exact)
      < abs(conv.approx_change_pct(md30, cx30, 200, False) - exact))
check("precio cae si sube el rendimiento y viceversa",
      conv.bond_price(100, 5, 10, 6) < 100 < conv.bond_price(100, 5, 10, 4))
ws, wl = conv.immunization_weights(10.0, 2.0, 30.0)
check("pesos barbell: duración = pasivo y suman 1",
      abs(ws + wl - 1) < 1e-12 and abs(ws * 2 + wl * 30 - 10) < 1e-9
      and abs(wl - 8 / 28) < 1e-12)

# --- datos reales publicados ---
def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())

i = load("inflation_summary.json")
check("inflación: común 2007-06, 232 meses, IPC 3.73% moderado",
      i["meta"]["common_start"] == "2007-06-30" and i["meta"]["months"] == 232
      and i["current"]["inflation_yoy_pct"] == 3.73
      and i["current"]["regime"].startswith("Moderada"))
regs = {r["regime"]: r for r in i["regimes"]}
check("régimen >6%: 16 meses 2021-2023, SPY/TLT real negativo, DBC positivo",
      regs["Muy alta >6%"]["months"] == 16
      and regs["Muy alta >6%"]["first_month"].startswith("2021")
      and regs["Muy alta >6%"]["SPY"]["real_ann_mean_pct"] < 0
      and regs["Muy alta >6%"]["TLT"]["real_ann_mean_pct"] < -20
      and regs["Muy alta >6%"]["DBC"]["real_ann_mean_pct"] > 0)
check("régimen bajo: SPY real > régimen muy alto",
      regs["Baja <2%"]["SPY"]["real_ann_mean_pct"]
      > regs["Muy alta >6%"]["SPY"]["real_ann_mean_pct"])
check("forward tras >6%: SPY mediano positivo, TLT negativo",
      i["forward_12m_median"][3]["SPY"] > 0
      and i["forward_12m_median"][3]["TLT"] < 0)
check("escenario inflación monótono decreciente",
      all(a["real_fisher_pct"] > b["real_fisher_pct"]
          for a, b in zip(i["scenario_grid"], i["scenario_grid"][1:])))

d = load("dollar_summary.json")
check("DXY 105.51 percentil alto; amplio percentil > DXY",
      d["current"]["dxy"] == 105.51
      and d["current"]["percentile_since_1971"] > 70
      and d["current"]["broad_percentile"] > d["current"]["percentile_since_1971"])
check("DXY máximo 1985 y mínimo 2008",
      d["current"]["max_date"].startswith("1985")
      and d["current"]["min_date"].startswith("2008"))
check("betas dólar: EEM/EFA/SPY negativas, UUP ≈ 1",
      d["betas"]["EEM"]["beta_vs_dxy_monthly"] < -1
      and d["betas"]["SPY"]["beta_vs_dxy_monthly"] < 0
      and abs(d["betas"]["UUP"]["beta_vs_dxy_monthly"] - 1) < 0.05)
dregs = d["regimes"]
check("dólar débil: DBC anualizado > dólar fuerte",
      dregs[0]["DBC"]["ann_mean_pct"] > dregs[2]["DBC"]["ann_mean_pct"])
check("sin mes parcial: corte mensual 2026-11-30",
      d["meta"]["cutoff"] == "2026-11-30")
check("escenario dólar: shock +10 castiga EEM (beta × shock)",
      abs(d["scenario_grid"][-1]["EEM"]
          - d["betas"]["EEM"]["beta_vs_dxy_monthly"] * 10) < 0.01)

v = load("vrp_summary.json")
h21 = [h for h in v["horizons"] if h["horizon_sessions"] == 21][0]
check("VRP 21 ses.: prima mediana >0, positiva >80%, peor <−60 en 2020",
      h21["premium_vol"]["median"] > 4
      and h21["premium_vol"]["pct_positive"] > 80
      and h21["premium_vol"]["min"] < -60
      and h21["premium_vol"]["min_date"].startswith("2020"))
check("VRP horizontes 5-63: prima mediana decrece con horizonte",
      [h["horizon_sessions"] for h in v["horizons"]] == [5, 10, 21, 42, 63]
      and v["horizons"][0]["premium_vol"]["median"]
      > v["horizons"][-1]["premium_vol"]["median"])
check("quintil VIX alto: prima mediana > quintil bajo",
      v["by_vix_quintile"][4]["premium_median_pp"]
      > v["by_vix_quintile"][0]["premium_median_pp"])
svxy, uvxy = v["products"]["SVXY"], v["products"]["UVXY"]
check("SVXY múltiplo >1 con DD <−90% y peor día <−50%",
      svxy["final_multiple"] > 1 and svxy["max_dd_pct"] < -90
      and svxy["worst_day_pct"] < -50)
check("UVXY múltiplo exacto ≈ 0 y CAGR muy negativo",
      uvxy["final_multiple_exact"] < 1e-6 and uvxy["cagr_pct"] < -50)
check("VIX actual = equilibrio RV del escenario",
      v["current"]["breakeven_rv_pct"] == v["current"]["vix"])

c = load("convexity_summary.json")
check("curva FRED: 10a nominal > real, breakeven = diferencia",
      c["curve"]["nominal"][2]["yield_pct"] > c["curve"]["real_tips"][1]["yield_pct"]
      and abs(c["curve"]["nominal"][2]["yield_pct"]
              - c["curve"]["real_tips"][1]["yield_pct"]
              - c["curve"]["breakeven_10y_pp"]) < 0.011)
bonds = {b["years"]: b for b in c["bonds"]}
check("duración y convexidad crecen con el plazo",
      bonds[2]["modified_duration"] < bonds[10]["modified_duration"]
      < bonds[30]["modified_duration"]
      and bonds[30]["convexity"] > 300)
g200 = [g for g in c["shock_grid"] if g["shock_bp"] == 200][0]
check("shock +200: exacto 30a entre duración sola y 0; convexidad acerca",
      g200["dur_30y_pct"] < g200["exact_30y_pct"] < 0
      and abs(g200["durconv_30y_pct"] - g200["exact_30y_pct"])
      < abs(g200["dur_30y_pct"] - g200["exact_30y_pct"]))
imm = c["immunization"]
check("barbell: duración = pasivo, convexidad > bullet",
      imm["duration_barbell"] == 10.0
      and imm["convexity_barbell"] > imm["convexity_bullet"])
par = {r["shock_bp"]: r for r in imm["parallel_grid"]}
check("paralelo ±100: superávit barbell > 0, bullet = 0",
      par[100]["surplus_barbell"] > 0 and par[-100]["surplus_barbell"] > 0
      and par[100]["surplus_bullet"] == 0)
check("giro empinamiento: barbell en déficit (forma, no nivel)",
      imm["twists"][2]["surplus_barbell"] < -3
      and imm["twists"][3]["surplus_barbell"] > 3)

# notebooks ola 10
for nb_name in ("inflacion_y_dolar.ipynb",
                "prima_vol_y_convexidad.ipynb"):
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
    except Exception as e:  # noqa: BLE001
        ok = False
        print("  error notebook:", e)
    check(f"notebook {nb_name}: celdas ejecutan contra outputs/", ok)

print(f"\n{len(FAIL)} FALLOS" if FAIL else "\nTests ola 10: todo OK")
sys.exit(1 if FAIL else 0)
