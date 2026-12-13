#!/usr/bin/env python3
"""Market refresh (English): sector rotation, VIX term structure, MXN carry.

Free sources only: yfinance (Yahoo Finance, adjusted closes; VIX indices are
levels) and FRED fredgraph.csv (OECD 3m interbank MX/US, DEXMXUS) via the
repo's cached loader. Cut-offs come from the data, never the calendar:
on a Sunday the last market close is Friday's, and the FRED rate
differential lags by weeks. That lag is printed on the page.

Writes docs/market-refresh-data.js and outputs/market_refresh.json.
Usage: .venv/bin/python tools/build_market_refresh.py [--refresh-fred]
"""
from __future__ import annotations
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.fred_wave14 import load_fred14

SECTORS = {
    "XLK": "Technology", "XLF": "Financials", "XLV": "Health care",
    "XLY": "Consumer discretionary", "XLP": "Consumer staples",
    "XLE": "Energy", "XLI": "Industrials", "XLB": "Materials",
    "XLRE": "Real estate", "XLU": "Utilities", "XLC": "Communication",
}
DEFENSIVE = ["XLP", "XLU", "XLV"]
VIX = {"^VIX9D": ("VIX9D", 9), "^VIX": ("VIX", 30),
       "^VIX3M": ("VIX3M", 90), "^VIX6M": ("VIX6M", 180)}


def pctile(series: pd.Series, value: float) -> float:
    s = series.dropna()
    return round(float((s <= value).mean() * 100), 1)


def ret_pct(s: pd.Series, sessions: int) -> float:
    s = s.dropna()
    return round(float((s.iloc[-1] / s.iloc[-1 - sessions] - 1) * 100), 2)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-fred", action="store_true")
    args = ap.parse_args()
    import yfinance as yf

    tickers = list(SECTORS) + ["SPY", "MXN=X"]
    raw = yf.download(tickers, period="3y", auto_adjust=True,
                      progress=False, threads=True)["Close"].dropna(how="all")
    if raw.empty:
        raise RuntimeError("yfinance download empty")
    # MXN=X prints on Sunday evening; the equity cut-off is SPY's last close.
    cutoff = raw["SPY"].dropna().index.max().date().isoformat()

    # --- sector rotation -------------------------------------------------
    rows = []
    for t, name in SECTORS.items():
        s = raw[t].dropna()
        ytd_base = s[s.index.year < s.index[-1].year].iloc[-1]
        rows.append({
            "ticker": t, "name": name,
            "r1m": ret_pct(s, 21), "r3m": ret_pct(s, 63),
            "r6m": ret_pct(s, 126), "r12m": ret_pct(s, 252),
            "ytd": round(float((s.iloc[-1] / ytd_base - 1) * 100), 2),
            "vs_spy_3m_pp": round(ret_pct(s, 63) - ret_pct(raw["SPY"], 63), 2),
        })
    for key in ("r3m", "r12m"):
        for i, r in enumerate(sorted(rows, key=lambda x: -x[key]), 1):
            r[f"rank_{key}"] = i
    for r in rows:
        r["rank_change"] = r["rank_r12m"] - r["rank_r3m"]  # + = climbing
    rows.sort(key=lambda x: -x["r3m"])
    spy = {k: ret_pct(raw["SPY"], n) for k, n in
           [("r1m", 21), ("r3m", 63), ("r6m", 126), ("r12m", 252)]}
    breadth = sum(1 for r in rows if r["vs_spy_3m_pp"] > 0)
    def_avg = round(float(np.mean([r["r3m"] for r in rows
                                   if r["ticker"] in DEFENSIVE])), 2)
    cyc_avg = round(float(np.mean([r["r3m"] for r in rows
                                   if r["ticker"] not in DEFENSIVE])), 2)

    # --- VIX term structure ----------------------------------------------
    vraw = yf.download(list(VIX), period="max", auto_adjust=False,
                       progress=False, threads=True)["Close"].dropna(how="all")
    vraw.columns = [VIX[c][0] for c in vraw.columns]
    common = vraw.dropna()
    latest = common.iloc[-1]
    slope = float(latest["VIX3M"] - latest["VIX"])
    slope_hist = common["VIX3M"] - common["VIX"]
    vix_block = {
        "date": common.index[-1].date().isoformat(),
        "common_start": common.index[0].date().isoformat(),
        "n_common": int(len(common)),
        "curve": [{"label": VIX[k][0], "days": VIX[k][1],
                   "value": round(float(latest[VIX[k][0]]), 2)}
                  for k in VIX],
        "slope_3m_minus_30d": round(slope, 2),
        "slope_percentile": pctile(slope_hist, slope),
        "slope_median": round(float(slope_hist.median()), 2),
        "pct_days_contango": round(float((slope_hist > 0).mean() * 100), 1),
        "vix_percentile": pctile(common["VIX"], float(latest["VIX"])),
        "vix_median": round(float(common["VIX"].median()), 2),
        "front_ratio_9d_30d": round(float(latest["VIX9D"] / latest["VIX"]), 3),
        "regime": "contango" if slope > 0 else "backwardation",
    }

    # --- MXN carry ---------------------------------------------------------
    fred = load_fred14(["IR3TIB01MXM156N", "IR3TIB01USM156N", "DEXMXUS"],
                       refresh=args.refresh_fred)
    mx = fred["IR3TIB01MXM156N"].dropna()
    us = fred["IR3TIB01USM156N"].dropna()
    diff = (mx - us).dropna()
    spot = raw["MXN=X"].dropna()
    carry = {
        "diff_pp": round(float(diff.iloc[-1]), 2),
        "diff_asof": (diff.index[-1] + pd.offsets.MonthEnd(0)).date().isoformat(),
        "mx_3m_pct": round(float(mx.iloc[-1]), 2),
        "us_3m_pct": round(float(us.iloc[-1]), 2),
        "diff_percentile": pctile(diff, float(diff.iloc[-1])),
        "diff_median_pp": round(float(diff.median()), 2),
        "spot": round(float(spot.iloc[-1]), 4),
        "spot_date": spot.index[-1].date().isoformat(),
        # + = peso depreciation (more MXN per USD)
        "spot_chg_1m_pct": ret_pct(spot, 21),
        "spot_chg_3m_pct": ret_pct(spot, 63),
        "spot_chg_12m_pct": ret_pct(spot, 252),
        "breakeven_depreciation_pct": round(float(diff.iloc[-1]), 2),
    }
    carry["carry_minus_spot_12m_pp"] = round(
        carry["diff_pp"] - carry["spot_chg_12m_pct"], 2)

    payload = {
        "meta": {
            "cutoff": cutoff,
            "refreshed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": "yfinance (Yahoo Finance), adjusted closes; VIX indices "
                      "are levels. FRED fredgraph.csv: IR3TIB01MXM156N, "
                      "IR3TIB01USM156N (OECD 3m interbank, monthly, lagged).",
            "note": "Educational analysis, not investment advice. Sector "
                    "returns are total-return (adjusted) SPDR ETFs. Carry is "
                    "rate-differential arithmetic, not a tradable strategy: "
                    "no forwards, costs or taxes, and the differential is "
                    "the latest FRED month, not today's policy rate.",
        },
        "sectors": rows, "spy": spy, "breadth_beating_spy_3m": breadth,
        "defensive_avg_3m": def_avg, "cyclical_avg_3m": cyc_avg,
        "vix": vix_block, "mxn_carry": carry,
    }
    (ROOT / "docs/market-refresh-data.js").write_text(
        "window.MARKET_REFRESH=" + json.dumps(payload, ensure_ascii=False) + ";\n")
    (ROOT / "outputs/market_refresh.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=1) + "\n")
    print("cutoff", cutoff, "| 3m leader", rows[0]["ticker"], rows[0]["r3m"],
          "| laggard", rows[-1]["ticker"], rows[-1]["r3m"],
          "| breadth vs SPY 3m", breadth, "/11")
    print("defensive 3m", def_avg, "cyclical 3m", cyc_avg, "SPY 3m", spy["r3m"])
    print("VIX curve", [(c["label"], c["value"]) for c in vix_block["curve"]],
          "slope", slope, "pctile", vix_block["slope_percentile"])
    print("MXN diff", carry["diff_pp"], "asof", carry["diff_asof"],
          "spot", carry["spot"], "12m chg", carry["spot_chg_12m_pct"])


if __name__ == "__main__":
    main()
