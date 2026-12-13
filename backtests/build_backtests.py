#!/usr/bin/env python3
"""Serie de backtests honestos: DCA vs lump sum, 60/40, oro, USD/MXN.

Datos reales: yfinance (Yahoo Finance), precios ajustados (auto_adjust=True)
para SPY/TLT/GLD; MXN=X es el spot USD/MXN (pesos por dólar, sin ajuste
posible: no paga dividendos ni intereses). Corte común: última sesión en
que cotizan los ETF (la cotización FX de fin de semana se descarta para
alinear). Coste base 10 pb por operación, igual que el flagship SOXL.
Efectivo gana 0%. Sin impuestos. Sharpe con rf=0, solo para comparar.

Genera: docs/backtests/backtests-data.js, outputs/backtests_summary.json
y las 5 páginas HTML de docs/backtests/ (los números salen del cálculo,
nunca se escriben a mano). Caché gitignored data/cache_backtests.csv.
Uso: .venv/bin/python backtests/build_backtests.py [--refresh]
"""
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.finance_stats import equity_stats, rebalance_annual, weekly  # noqa: E402

CACHE = ROOT / "data" / "cache_backtests.csv"
COST_BP = 10.0
TICKERS = ["SPY", "TLT", "GLD", "MXN=X"]
SOURCE = ("yfinance (Yahoo Finance); SPY/TLT/GLD con precios ajustados por "
          "dividendos y splits (auto_adjust=True); MXN=X spot USD/MXN")


def load(refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(t in df.columns and df[t].notna().any() for t in TICKERS):
            return df[TICKERS]
    import yfinance as yf
    raw = yf.download(TICKERS, period="max", auto_adjust=True,
                      progress=False, threads=True)
    close = raw["Close"].dropna(how="all")
    if close.empty or any(close[t].notna().sum() == 0 for t in TICKERS):
        raise RuntimeError("descarga vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    close.sort_index().to_csv(CACHE)
    return close[TICKERS]


# ---------- piezas puras (testeables sin red) ----------

def dca_vs_lump(monthly: pd.Series, horizon_m: int, monthly_amt: float = 1000.0,
                cost_bp: float = COST_BP) -> pd.DataFrame:
    """Cada mes como fecha de arranque: lump = todo el dinero el día 1;
    DCA = `monthly_amt` al cierre de cada mes durante `horizon_m` meses.
    Ambos se valoran al cierre del mes `horizon_m`. El efectivo en espera
    gana 0% y cada compra paga `cost_bp`."""
    p = monthly.dropna().to_numpy(dtype=float)
    dates = monthly.dropna().index
    c = 1 - cost_bp / 1e4
    rows = []
    for i in range(len(p) - horizon_m):
        total = monthly_amt * horizon_m
        lump = total * c / p[i] * p[i + horizon_m]
        shares = sum(monthly_amt * c / p[i + k] for k in range(horizon_m))
        dca = shares * p[i + horizon_m]
        rows.append({"start": dates[i], "lump": lump, "dca": dca,
                     "diff_pct": (lump / dca - 1) * 100})
    return pd.DataFrame(rows).set_index("start")


def calendar_returns(equity: pd.Series) -> dict:
    y = equity.resample("YE").last().dropna()
    r = y.pct_change().dropna() * 100
    return {str(d.year): round(float(v), 1) for d, v in r.items()}


def stats100(equity: pd.Series) -> dict:
    """equity_stats sobre serie rebased a 100 (mismo múltiplo/CAGR)."""
    return equity_stats(equity / equity.iloc[0] * 100)


def series_payload(named: dict[str, pd.Series]) -> dict:
    """Series semanales rebased a 100 sobre fechas comunes."""
    df = pd.DataFrame(named).dropna()
    out = {"dates": None, "series": {}}
    for k in df.columns:
        d, v = weekly(df[k] / df[k].iloc[0] * 100)
        out["dates"] = d
        out["series"][k] = v
    return out


# ---------- los cuatro backtests ----------

def build_dca(spy: pd.Series) -> dict:
    monthly = spy.resample("ME").last().dropna()
    horizons = {}
    for h in (12, 36, 60):
        r = dca_vs_lump(monthly, h)
        bins = np.histogram(r["diff_pct"], bins=24)
        horizons[str(h)] = {
            "windows": int(len(r)),
            "first_start": str(r.index[0].date()),
            "last_start": str(r.index[-1].date()),
            "lump_win_pct": round(float((r["diff_pct"] > 0).mean()) * 100, 1),
            "median_diff_pct": round(float(r["diff_pct"].median()), 2),
            "mean_diff_pct": round(float(r["diff_pct"].mean()), 2),
            "p10_diff_pct": round(float(r["diff_pct"].quantile(.10)), 1),
            "p90_diff_pct": round(float(r["diff_pct"].quantile(.90)), 1),
            "worst_for_lump": {"start": str(r["diff_pct"].idxmin().date()),
                               "diff_pct": round(float(r["diff_pct"].min()), 1)},
            "best_for_lump": {"start": str(r["diff_pct"].idxmax().date()),
                              "diff_pct": round(float(r["diff_pct"].max()), 1)},
            "hist_edges": [round(float(x), 1) for x in bins[1]],
            "hist_counts": [int(x) for x in bins[0]],
        }
    return {"horizons": horizons, "monthly_obs": int(len(monthly))}


def build_6040(px: pd.DataFrame) -> dict:
    df = px[["SPY", "TLT"]].dropna()
    init = 1 - COST_BP / 1e4
    reb, turnover = rebalance_annual(df, {"SPY": .6, "TLT": .4}, COST_BP)
    eq = {
        "rebalanceado": reb * init,
        "sin_rebalancear": (.6 * df["SPY"] / df["SPY"].iloc[0]
                            + .4 * df["TLT"] / df["TLT"].iloc[0]) * init,
        "spy": df["SPY"] / df["SPY"].iloc[0] * init,
        "tlt": df["TLT"] / df["TLT"].iloc[0] * init,
    }
    w_end = .6 * df["SPY"].iloc[-1] / df["SPY"].iloc[0]
    w_end /= w_end + .4 * df["TLT"].iloc[-1] / df["TLT"].iloc[0]
    return {
        "stats": {k: stats100(v) for k, v in eq.items()},
        "chart": series_payload(eq),
        "calendar": {k: calendar_returns(eq[k]) for k in ("rebalanceado", "spy")},
        "turnover_per_year": turnover,
        "drift_spy_weight_end_pct": round(float(w_end) * 100, 1),
        "corr_spy_tlt": round(float(df.pct_change().corr().iloc[0, 1]), 2),
        "year_2022": {k: calendar_returns(v).get("2022") for k, v in eq.items()},
    }


def build_gold(px: pd.DataFrame) -> dict:
    df = px[["SPY", "TLT", "GLD"]].dropna()
    init = 1 - COST_BP / 1e4
    p6040, _ = rebalance_annual(df, {"SPY": .6, "TLT": .4}, COST_BP)
    p_gold, turn = rebalance_annual(
        df, {"SPY": .54, "TLT": .36, "GLD": .10}, COST_BP)
    eq = {"gld": df["GLD"] / df["GLD"].iloc[0] * init,
          "spy": df["SPY"] / df["SPY"].iloc[0] * init,
          "p6040": p6040 * init, "p6040_oro": p_gold * init}
    rets = df.pct_change().dropna()

    def window(a, b):
        s = df.loc[a:b]
        return {t: round(float(s[t].iloc[-1] / s[t].iloc[0] - 1) * 100, 1)
                for t in df.columns}
    return {
        "stats": {k: stats100(v) for k, v in eq.items()},
        "chart": series_payload(eq),
        "calendar_gld": calendar_returns(eq["gld"]),
        "corr_gld_spy": round(float(rets.corr().loc["GLD", "SPY"]), 2),
        "corr_gld_tlt": round(float(rets.corr().loc["GLD", "TLT"]), 2),
        "turnover_per_year": turn,
        "crises": {"gfc_2008_09_a_2009_03": window("2008-09-01", "2009-03-31"),
                   "covid_2020_02_19_a_03_23": window("2020-02-19", "2020-03-23"),
                   "ano_2022": window("2021-12-31", "2022-12-31")},
    }


def build_mxn(px: pd.DataFrame, cutoff: pd.Timestamp) -> dict:
    fx = px["MXN=X"].dropna()
    fx = fx[fx.index <= cutoff]
    years = (fx.index[-1] - fx.index[0]).days / 365.25
    rets = fx.pct_change().dropna()
    roll12 = (fx / fx.shift(252) - 1) * 100
    roll5 = (fx / fx.shift(252 * 5) - 1) * 100
    common = pd.DataFrame({"SPY": px["SPY"], "FX": fx}).dropna()
    spy_usd = common["SPY"] / common["SPY"].iloc[0]
    spy_mxn = (common["SPY"] * common["FX"]
               / (common["SPY"].iloc[0] * common["FX"].iloc[0]))
    return {
        "start": str(fx.index[0].date()), "end": str(fx.index[-1].date()),
        "spot_start": round(float(fx.iloc[0]), 2),
        "spot_end": round(float(fx.iloc[-1]), 2),
        "spot_min": {"value": round(float(fx.min()), 2),
                     "date": str(fx.idxmin().date())},
        "spot_max": {"value": round(float(fx.max()), 2),
                     "date": str(fx.idxmax().date())},
        "depreciation_cagr_pct": round(
            float((fx.iloc[-1] / fx.iloc[0]) ** (1 / years) - 1) * 100, 2),
        "vol_pct": round(float(rets.std() * math.sqrt(252)) * 100, 1),
        "worst_12m": {"end": str(roll12.idxmax().date()),
                      "pct": round(float(roll12.max()), 1)},
        "best_12m": {"end": str(roll12.idxmin().date()),
                     "pct": round(float(roll12.min()), 1)},
        "roll5_median_pct": round(float(roll5.median()), 1),
        "roll5_p90_pct": round(float(roll5.quantile(.9)), 1),
        "calendar": calendar_returns(fx),
        "chart_spot": series_payload({"spot": fx}),
        "spy_usd_stats": stats100(spy_usd), "spy_mxn_stats": stats100(spy_mxn),
        "chart_spy": series_payload({"spy_usd": spy_usd, "spy_mxn": spy_mxn}),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    px = load(args.refresh)
    cutoff = px[["SPY", "TLT", "GLD"]].dropna().index[-1]
    px = px[px.index <= cutoff]
    data = {
        "meta": {"source": SOURCE, "cutoff": str(cutoff.date()),
                 "cost_bp": COST_BP, "cash_yield_pct": 0,
                 "sharpe_rf": 0,
                 "first_obs": {t: str(px[t].dropna().index[0].date())
                               for t in TICKERS}},
        "dca": build_dca(px["SPY"].dropna()),
        "p6040": build_6040(px),
        "oro": build_gold(px),
        "mxn": build_mxn(px, cutoff),
    }
    out_js = ROOT / "docs" / "backtests" / "backtests-data.js"
    out_js.parent.mkdir(parents=True, exist_ok=True)
    out_js.write_text("window.BACKTESTS_DATA = "
                      + json.dumps(data, ensure_ascii=False) + ";\n")
    summary = {k: v for k, v in data.items()}
    (ROOT / "outputs" / "backtests_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    from pages import write_pages
    write_pages(ROOT / "docs" / "backtests", data)
    d, p, o, m = data["dca"]["horizons"]["12"], data["p6040"], data["oro"], data["mxn"]
    print(f"corte {data['meta']['cutoff']}")
    print(f"DCA12: lump gana {d['lump_win_pct']}% de {d['windows']} ventanas, "
          f"mediana {d['median_diff_pct']:+.2f}%")
    for k, s in p["stats"].items():
        print(f"60/40 {k}: {s['final_multiple']}x CAGR {s['cagr_pct']}% "
              f"DD {s['max_dd_pct']}%")
    for k, s in o["stats"].items():
        print(f"oro {k}: {s['final_multiple']}x CAGR {s['cagr_pct']}% "
              f"DD {s['max_dd_pct']}%")
    print(f"MXN: {m['spot_start']}->{m['spot_end']} "
          f"deprec. {m['depreciation_cagr_pct']}%/año vol {m['vol_pct']}%")


if __name__ == "__main__":
    main()
