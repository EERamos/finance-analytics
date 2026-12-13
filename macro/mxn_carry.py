#!/usr/bin/env python3
"""LVI. Carry del peso: cobrar el diferencial, pagar el crash.

Descomposición mensual sin apalancar, largo MXN fondeado en USD:
retorno log aprox. = (i_MX - i_US)/12 - Δln(USDMXN), con tipos
interbancarios 3m OCDE en FRED (IR3TIB01MXM156N/IR3TIB01USM156N,
medias mensuales, rezagados 1 mes para no usar el tipo del mes que
termina) y DEXMXUS (MXN por USD, H.10, fin de mes). Diferencial
largo OCDE (IRLTLT01MXM156N/IRLTLT01USM156N) solo como contexto.
Perfil de crash: peores meses, asimetría, meses en que el carry
mensual no cubre la depreciación. Enlace con la sección XVIII
(SPY en MXN): correlación carry-SPY y carry en meses malos de SPY
(yfinance mensual). Sin costes, impuestos, forwards ni TIIE/Cetes
tradables: es la aritmética del diferencial, no una estrategia
ejecutable tal cual. Escenario: diferencial supuesto -> retorno
12m según depreciación supuesta (aritmética).
Uso: macro/mxn_carry.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import monthly, pctile
from common.fred_wave14 import load_fred14, SOURCE as FRED_SOURCE


def carry_return_12m(diff_pp: float, depreciation_pct: float) -> float:
    """Retorno aprox. 12m (%) = diferencial - depreciación del peso."""
    return round(diff_pp - depreciation_pct, 2)


def monthly_carry(diff_pp: pd.Series, fx: pd.Series) -> pd.DataFrame:
    """Componentes mensuales: carry, FX y total (log, %)."""
    d = pd.DataFrame({"diff": diff_pp.shift(1), "fx": fx}).dropna()
    d["carry_pct"] = d["diff"] / 12
    d["fx_pct"] = -np.log(d["fx"] / d["fx"].shift(1)) * 100
    d["total_pct"] = d["carry_pct"] + d["fx_pct"]
    return d.dropna()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    mx3 = monthly(fred["IR3TIB01MXM156N"])
    us3 = monthly(fred["IR3TIB01USM156N"])
    diff = (mx3 - us3).dropna()
    diff_lt = (monthly(fred["IRLTLT01MXM156N"])
               - monthly(fred["IRLTLT01USM156N"])).dropna()
    fx = fred["DEXMXUS"].dropna().resample("ME").last().dropna()
    fx = fx[fx.index <= pd.Timestamp("2026-11-30")]
    d = monthly_carry(diff, fx)
    equity = np.exp(d["total_pct"].cumsum() / 100)
    dd = equity / equity.cummax() - 1
    years = len(d) / 12
    worst = d.nsmallest(10, "total_pct")
    # SPY en USD y en MXN (sección XVIII), mensual común con el carry
    spy_m = prices[["SPY", "MXN=X"]].dropna().resample("ME").last().dropna()
    spy_m = spy_m[spy_m.index <= pd.Timestamp("2026-11-30")]
    spy_ret = np.log(spy_m["SPY"] / spy_m["SPY"].shift(1)) * 100
    spy_mxn_ret = (np.log((spy_m["SPY"] * spy_m["MXN=X"])
                          / (spy_m["SPY"] * spy_m["MXN=X"]).shift(1)) * 100)
    both = pd.DataFrame({"carry": d["total_pct"], "spy": spy_ret,
                         "spy_mxn": spy_mxn_ret}).dropna()
    spy_down = both[both["spy"] < 0]
    spy_worst_decile = both[both["spy"] <= both["spy"].quantile(0.1)]
    eras = []
    for name, a, b in [("1998–2007", "1998-01-31", "2007-12-31"),
                       ("2008–2019", "2008-01-31", "2019-12-31"),
                       ("2020–2026", "2020-01-31", "2026-11-30")]:
        seg = d[(d.index >= a) & (d.index <= b)]
        if len(seg) < 12:
            continue
        eq = np.exp(seg["total_pct"].cumsum() / 100)
        eras.append({
            "era": name, "months": int(len(seg)),
            "diff_median_pp": round(float(seg["diff"].median()), 2),
            "carry_sum_pct": round(float(seg["carry_pct"].sum()), 1),
            "fx_sum_pct": round(float(seg["fx_pct"].sum()), 1),
            "total_cagr_pct": round(float(
                (eq.iloc[-1] ** (12 / len(seg)) - 1) * 100), 2),
            "worst_month_pct": round(float(seg["total_pct"].min()), 2),
            "pct_months_positive": round(
                float((seg["total_pct"] > 0).mean()) * 100, 1)})
    grid = []
    for diff_pp in (0, 2, 4, 6, 8, 10):
        grid.append({"diff_pp": diff_pp,
                     "ret_dep_m10_pct": carry_return_12m(diff_pp, -10),
                     "ret_dep_0_pct": carry_return_12m(diff_pp, 0),
                     "ret_dep_10_pct": carry_return_12m(diff_pp, 10),
                     "ret_dep_20_pct": carry_return_12m(diff_pp, 20)})
    cur = {
        "mx_3m_pct": round(float(mx3.dropna().iloc[-1]), 2),
        "us_3m_pct": round(float(us3.dropna().iloc[-1]), 2),
        "diff_pp": round(float(diff.iloc[-1]), 2),
        "diff_asof": str(diff.index[-1].date()),
        "diff_percentile": pctile(diff, float(diff.iloc[-1])),
        "diff_median_pp": round(float(diff.median()), 2),
        "diff_max_pp": round(float(diff.max()), 2),
        "diff_max_date": str(diff.idxmax().date()),
        "diff_lt_pp": round(float(diff_lt.iloc[-1]), 2),
        "usdmxn": round(float(fx.iloc[-1]), 2),
        "usdmxn_asof": str(fx.index[-1].date()),
        "start_month": str(d.index[0].date()),
        "months": int(len(d)), "years": round(years, 1),
        "multiple": round(float(equity.iloc[-1]), 3),
        "cagr_pct": round(float((equity.iloc[-1] ** (1 / years) - 1)
                                * 100), 2),
        "vol_pct": round(float(d["total_pct"].std() * np.sqrt(12)), 1),
        "max_dd_pct": round(float(dd.min()) * 100, 1),
        "max_dd_date": str(dd.idxmin().date()),
        "carry_sum_pct": round(float(d["carry_pct"].sum()), 1),
        "fx_sum_pct": round(float(d["fx_pct"].sum()), 1),
        "pct_months_positive": round(float((d["total_pct"] > 0).mean())
                                     * 100, 1),
        "worst_month_pct": round(float(d["total_pct"].min()), 2),
        "worst_month_date": str(d["total_pct"].idxmin().date()),
        "best_month_pct": round(float(d["total_pct"].max()), 2),
        "skew_monthly": round(float(d["total_pct"].skew()), 2),
        "months_fx_loss_gt_carry": int((d["fx_pct"]
                                        < -d["carry_pct"]).sum()),
        "corr_carry_spy": round(float(both["carry"].corr(both["spy"])), 3),
        "carry_median_spy_down_pct": round(
            float(spy_down["carry"].median()), 2),
        "carry_median_spy_worst_decile_pct": round(
            float(spy_worst_decile["carry"].median()), 2),
        "spy_down_months": int(len(spy_down)),
    }
    chart = pd.DataFrame({"equity": equity,
                          "fx_index": fx.reindex(equity.index)
                          / fx.reindex(equity.index).iloc[0] * 100})
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "IR3TIB01MXM156N, IR3TIB01USM156N, "
                           "IRLTLT01MXM156N, IRLTLT01USM156N, DEXMXUS "
                           "(FRED); SPY, MXN=X (yfinance mensual)",
                 "cutoff": cur["diff_asof"],
                 "note": "interbancario OCDE, no TIIE/Cetes tradable; "
                         "sin costes/impuestos/forwards; mensual log "
                         "aprox., sin apalancar; diferencial rezagado "
                         "1 mes"},
        "current": cur, "eras": eras, "scenario_grid": grid,
        "worst_months": [{"date": str(t.date()),
                          "diff_pp": round(float(r["diff"]), 2),
                          "carry_pct": round(float(r["carry_pct"]), 2),
                          "fx_pct": round(float(r["fx_pct"]), 2),
                          "total_pct": round(float(r["total_pct"]), 2)}
                         for t, r in worst.iterrows()],
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "carry_equity": [round(float(v * 100), 2)
                                    for v in chart["equity"]],
                   "fx_index": [None if pd.isna(v) else round(float(v), 2)
                                for v in chart["fx_index"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred14(["IR3TIB01MXM156N", "IR3TIB01USM156N",
                        "IRLTLT01MXM156N", "IRLTLT01USM156N", "DEXMXUS"],
                       refresh=args.refresh)
    prices = load(["SPY", "MXN=X"], refresh=args.refresh,
                  cache_name="cache_wave14.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "mxncarry_summary.json", out)
    write_js(ROOT / "docs" / "mxncarry-data.js", "MXNCARRY_DATA", out)
    c = out["current"]
    print(f"diferencial 3m {c['diff_pp']} pp ({c['diff_asof']}, pct "
          f"{c['diff_percentile']}) USDMXN {c['usdmxn']} carry "
          f"{c['multiple']}x CAGR {c['cagr_pct']}% DD {c['max_dd_pct']}% "
          f"peor mes {c['worst_month_pct']}% ({c['worst_month_date']})")


if __name__ == "__main__":
    main()
