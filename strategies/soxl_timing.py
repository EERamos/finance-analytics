#!/usr/bin/env python3
"""Backtest honesto de la estrategia SOXL de 3 señales (timing semanal).

Reglas (evaluadas al cierre semanal, última sesión de cada semana):
  ENTRADA (todas):  a) SMH > media móvil de 200 días
                    b) SMH está más por encima de su MM200 que SPY de la suya
                    c) movimiento diario medio |ret| de SOXL (21 sesiones) < umbral (5%)
  SALIDA (alguna):  SMH < MM200  |  mov. diario medio de SOXL > 10%
                    |  SMH cae >10% en 5 sesiones
Ejecución: cierre de la siguiente sesión bursátil tras la señal (sin look-ahead).
Coste base: 10 pb por operación (comisión+slippage supuestos; ver rejilla).
SMH = proxy del índice de semiconductores; SPY = S&P 500; SOXL = activo (3x diario).
Datos: yfinance (precios ajustados); respaldo Stooq; respaldo caché local.
Análisis/educación únicamente, no es asesoramiento de inversión.

Uso:  python strategies/soxl_timing.py [--cost-bp 10] [--vol-entry 0.05]
"""
from __future__ import annotations
import argparse, io, json, sys, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_prices.csv"
# SOXX replica el mismo índice que SOXL (ICE Semiconductor; antes PHLX SOX): base del decay.
TICKERS = ["SOXL", "SMH", "SPY", "XLP", "XLK", "SOXX"]


def fetch_yfinance() -> pd.DataFrame:
    import yfinance as yf
    frames = {}
    for t in TICKERS:
        df = yf.download(t, period="max", auto_adjust=True, progress=False)
        if df is None or len(df) == 0:
            raise RuntimeError(f"yfinance sin datos para {t}")
        close = df["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        frames[t] = close.rename(t)
    return pd.concat(frames.values(), axis=1, sort=True).sort_index()


def fetch_stooq() -> pd.DataFrame:
    frames = {}
    for t in TICKERS:
        url = f"https://stooq.com/q/d/l/?s={t.lower()}.us&i=d"
        raw = urllib.request.urlopen(url, timeout=30).read().decode()
        if "Date" not in raw[:200]:
            raise RuntimeError(f"Stooq bloqueado/sin CSV para {t}")
        df = pd.read_csv(io.StringIO(raw), parse_dates=["Date"]).set_index("Date")
        frames[t] = df["Close"].rename(t)
    return pd.concat(frames.values(), axis=1, sort=True).sort_index()


def load_prices(refresh: bool = False) -> tuple[pd.DataFrame, str]:
    if not refresh and CACHE.exists():
        df = pd.read_csv(CACHE, parse_dates=["Date"]).set_index("Date")
        if set(TICKERS) <= set(df.columns):  # caché vieja sin SOXX: se vuelve a descargar
            return df, "caché local de yfinance (Yahoo Finance, precios ajustados); --refresh actualiza"
    errors = []
    for name, fn in [("yfinance (Yahoo Finance, precios ajustados)", fetch_yfinance),
                     ("Stooq CSV", fetch_stooq)]:
        try:
            df = fn()
            CACHE.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(CACHE, index_label="Date")
            return df, name
        except Exception as e:  # noqa: BLE001
            errors.append(f"{name}: {e}")
    if CACHE.exists():
        df = pd.read_csv(CACHE, parse_dates=["Date"]).set_index("Date")
        return df, "caché local (fuentes en vivo fallaron: " + "; ".join(errors) + ")"
    raise RuntimeError("Sin datos. " + "; ".join(errors))


def indicators(px: pd.DataFrame) -> pd.DataFrame:
    """Indicadores diarios a partir de precios ajustados alineados por fecha."""
    d = pd.DataFrame(index=px.index)
    for c in ["SOXL", "SMH", "SPY"]:
        d[c] = px[c]
    d["smh_ma200"] = px["SMH"].rolling(200).mean()
    d["spy_ma200"] = px["SPY"].rolling(200).mean()
    d["smh_dist"] = px["SMH"] / d["smh_ma200"] - 1
    d["spy_dist"] = px["SPY"] / d["spy_ma200"] - 1
    d["soxl_absret21"] = px["SOXL"].pct_change().abs().rolling(21).mean()
    d["smh_ret5"] = px["SMH"].pct_change(5)
    return d


def weekly_signals(d: pd.DataFrame, vol_entry: float = 0.05) -> pd.DataFrame:
    """Última sesión de cada semana ISO; señales con datos hasta ese cierre."""
    w = d.dropna(subset=["SOXL", "SMH", "SPY", "smh_ma200", "spy_ma200",
                         "soxl_absret21", "smh_ret5"]).copy()
    # última fila de cada semana (año-semana ISO)
    key = w.index.isocalendar()
    w["_yw"] = list(zip(key["year"].astype(int), key["week"].astype(int)))
    w = w[~w.duplicated("_yw", keep="last")].drop(columns="_yw")
    w["entry"] = (w["SMH"] > w["smh_ma200"]) & (w["smh_dist"] > w["spy_dist"]) \
        & (w["soxl_absret21"] < vol_entry)
    w["exit"] = (w["SMH"] < w["smh_ma200"]) | (w["soxl_absret21"] > 0.10) \
        | (w["smh_ret5"] < -0.10)
    return w


def run_backtest(px: pd.DataFrame, cost_bp: float = 10.0,
                 vol_entry: float = 0.05) -> dict:
    d = indicators(px)
    w = weekly_signals(d, vol_entry)
    start = w.index[0]
    daily = d.loc[start:].copy()          # ventana del backtest
    dates = daily.index
    pos_of = {dt: i for i, dt in enumerate(dates)}
    cost = cost_bp / 10_000.0

    trades, invested, entry_exec = [], False, None
    # posición para el retorno del día t: comprado si exec_compra < t <= exec_venta
    position = pd.Series(0.0, index=dates)
    cost_days = []  # (fecha ejecución, tipo)
    open_trade = None
    for sig_date, row in w.iterrows():
        # ejecución: siguiente sesión tras la señal
        nxt = dates[dates > sig_date]
        if len(nxt) == 0:
            continue
        exec_date = nxt[0]
        if not invested and bool(row["entry"]):
            invested, entry_exec = True, exec_date
            cost_days.append(exec_date)
            open_trade = {"signal_date": str(sig_date.date()),
                          "entry_date": str(exec_date.date()),
                          "entry_price": round(float(daily.at[exec_date, "SOXL"]), 4)}
        elif invested and bool(row["exit"]):
            invested = False
            cost_days.append(exec_date)
            position.loc[(dates > entry_exec) & (dates <= exec_date)] = 1.0
            open_trade.update({
                "exit_signal_date": str(sig_date.date()),
                "exit_date": str(exec_date.date()),
                "exit_price": round(float(daily.at[exec_date, "SOXL"]), 4)})
            open_trade["return_pct"] = round(
                (open_trade["exit_price"] / open_trade["entry_price"] - 1) * 100, 2)
            trades.append(open_trade)
            open_trade, entry_exec = None, None
    if invested and entry_exec is not None:
        position.loc[dates > entry_exec] = 1.0
        open_trade.update({"exit_date": None, "exit_price": None,
                           "return_pct": round((float(daily["SOXL"].iloc[-1])
                                                / open_trade["entry_price"] - 1) * 100, 2),
                           "open": True})
        trades.append(open_trade)

    ret_soxl = daily["SOXL"].pct_change().fillna(0.0)
    strat_ret = position * ret_soxl
    equity = (1 + strat_ret).cumprod()
    for cd in cost_days:  # coste aplicado el día de ejecución
        equity.loc[cd:] *= (1 - cost)
    bh_soxl = (daily["SOXL"] / daily["SOXL"].iloc[0]) * (1 - cost)
    bh_spy = (daily["SPY"] / daily["SPY"].iloc[0]) * (1 - cost)
    # normalizar estrategia a 1 en la fecha inicial (antes de retornos)
    equity = equity / equity.iloc[0] if equity.iloc[0] != 0 else equity

    def stats(eq: pd.Series, rets: pd.Series | None = None) -> dict:
        r = eq.pct_change().dropna() if rets is None else rets
        years = (eq.index[-1] - eq.index[0]).days / 365.25
        dd = eq / eq.cummax() - 1
        vol = float(r.std(ddof=1) * np.sqrt(252))
        sharpe = float(r.mean() / r.std(ddof=1) * np.sqrt(252)) if r.std(ddof=1) > 0 else 0.0
        return {"final_multiple": round(float(eq.iloc[-1]), 3),
                "total_return_pct": round(float(eq.iloc[-1] - 1) * 100, 1),
                "cagr_pct": round(float(eq.iloc[-1] ** (1 / years) - 1) * 100, 2),
                "vol_pct": round(vol * 100, 1),
                "sharpe": round(sharpe, 2),
                "max_drawdown_pct": round(float(dd.min()) * 100, 1),
                "max_dd_date": str(dd.idxmin().date())}

    closed = [t for t in trades if not t.get("open")]
    summary = {
        "start": str(dates[0].date()), "end": str(dates[-1].date()),
        "cost_bp": cost_bp, "vol_entry_pct": vol_entry * 100,
        "n_entries": len(trades), "n_closed": len(closed),
        "time_in_market_pct": round(float(position.iloc[1:].mean()) * 100, 1),
        "win_rate_pct": (round(100 * np.mean([t["return_pct"] > 0 for t in closed]), 1)
                         if closed else None),
        "currently_invested": bool(invested),
        "strategy": stats(equity), "buy_hold_soxl": stats(bh_soxl),
        "buy_hold_spy": stats(bh_spy),
    }
    # series semanales para la web (última sesión de cada semana)
    wk = pd.DataFrame({"strategy": equity, "soxl": bh_soxl, "spy": bh_spy,
                       "position": position})
    key = wk.index.isocalendar()
    wk["_yw"] = list(zip(key["year"].astype(int), key["week"].astype(int)))
    wk = wk[~wk.duplicated("_yw", keep="last")].drop(columns="_yw")
    if wk.index[-1] != dates[-1]:
        wk.loc[dates[-1]] = [equity.iloc[-1], bh_soxl.iloc[-1],
                              bh_spy.iloc[-1], position.iloc[-1]]
    dd = wk["strategy"] / wk["strategy"].cummax() - 1
    series = {"dates": [str(x.date()) for x in wk.index],
              "strategy": [round(float(x), 4) for x in wk["strategy"]],
              "soxl": [round(float(x), 4) for x in wk["soxl"]],
              "spy": [round(float(x), 4) for x in wk["spy"]],
              "drawdown_pct": [round(float(x) * 100, 2) for x in dd],
              "position": [int(x) for x in wk["position"]]}
    return {"summary": summary, "trades": trades, "series": series,
            "_equity_daily": equity, "_daily": daily}


def decay_block(px: pd.DataFrame, start: str) -> dict:
    """SOXL real vs 3x diario hipotético sobre SOXX (sin comisiones ni costo de
    financiamiento) vs SOXX. SOXX y SOXL replican el mismo índice; SMH no."""
    d = px.loc[start:, ["SOXL", "SOXX"]].dropna()
    soxx_ret = d["SOXX"].pct_change().fillna(0.0)
    hypo3x = (1 + 3 * soxx_ret).cumprod()
    out = {"start": str(d.index[0].date()), "end": str(d.index[-1].date()),
           "underlying": "SOXX",
           "soxx_multiple": round(float(d["SOXX"].iloc[-1] / d["SOXX"].iloc[0]), 2),
           "soxl_multiple": round(float(d["SOXL"].iloc[-1] / d["SOXL"].iloc[0]), 2),
           "hypo3x_soxx_multiple": round(float(hypo3x.iloc[-1]), 2)}
    wk = pd.DataFrame({"soxx": d["SOXX"] / d["SOXX"].iloc[0],
                       "soxl": d["SOXL"] / d["SOXL"].iloc[0], "hypo": hypo3x})
    key = wk.index.isocalendar()
    wk["_yw"] = list(zip(key["year"].astype(int), key["week"].astype(int)))
    wk = wk[~wk.duplicated("_yw", keep="last")].drop(columns="_yw")
    out["series"] = {"dates": [str(x.date()) for x in wk.index],
                     **{c: [round(float(v), 4) for v in wk[c]]
                        for c in ["soxx", "soxl", "hypo"]}}
    # años calendario: retorno SOXL vs 3x el de SOXX (muestra el decay en años laterales).
    # Base = cierre del año anterior (el primer año de la ventana parte de su primer cierre).
    yrs, prev = [], None
    for y, g in d.groupby(d.index.year):
        if len(g) >= 100:
            base = prev if prev is not None else g.iloc[0]
            yrs.append({"year": int(y),
                        "soxx_pct": round(float(g["SOXX"].iloc[-1] / base["SOXX"] - 1) * 100, 1),
                        "soxl_pct": round(float(g["SOXL"].iloc[-1] / base["SOXL"] - 1) * 100, 1)})
        prev = g.iloc[-1]
    out["years"] = yrs
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cost-bp", type=float, default=10.0)
    ap.add_argument("--vol-entry", type=float, default=0.05)
    ap.add_argument("--refresh", action="store_true", help="forzar descarga nueva")
    args = ap.parse_args()

    px, source = load_prices(refresh=args.refresh)
    px = px.sort_index()
    base = run_backtest(px, args.cost_bp, args.vol_entry)
    s = base["summary"]

    # rejilla precalculada para la web: coste x umbral de volatilidad de entrada
    grid = {}
    for cb in [0, 5, 10, 25, 50]:
        for ve in [0.03, 0.04, 0.05, 0.06, 0.08]:
            r = run_backtest(px, cb, ve)
            grid[f"{cb}|{ve}"] = {"summary": r["summary"],
                                  "strategy": r["series"]["strategy"],
                                  "drawdown_pct": r["series"]["drawdown_pct"],
                                  "position": r["series"]["position"],
                                  "trades": r["trades"]}

    payload = {
        "meta": {"source": source, "cutoff": s["end"], "start": s["start"],
                 "tickers": {"asset": "SOXL", "semis_proxy": "SMH", "benchmark": "SPY"},
                 "generated_by": "strategies/soxl_timing.py"},
        "summary": s, "trades": base["trades"], "series": base["series"],
        "grid": grid, "decay": decay_block(px, s["start"]),
    }
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "outputs").mkdir(exist_ok=True)
    (ROOT / "docs" / "soxl-data.js").write_text(
        "window.SOXL_DATA = " + json.dumps(payload) + ";\n", encoding="utf-8")
    (ROOT / "outputs" / "soxl_summary.json").write_text(
        json.dumps({"meta": payload["meta"], "summary": s,
                    "decay": {k: v for k, v in payload["decay"].items()
                              if k != "series"}}, indent=2, ensure_ascii=False),
        encoding="utf-8")
    try:  # PNG solo local (gitignored): la web dibuja en canvas
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        eq = base["_equity_daily"]
        fig, ax = plt.subplots(figsize=(10, 4.5))
        ax.plot(eq.index, eq.values, color="#14532d", lw=1.4, label="Estrategia")
        ax.set_yscale("log"); ax.legend(); ax.set_title("SOXL 3 señales, equity (log)")
        fig.tight_layout(); fig.savefig(ROOT / "outputs" / "soxl_equity.png", dpi=130)
    except Exception as e:  # noqa: BLE001
        print(f"(sin PNG: {e})", file=sys.stderr)

    print(json.dumps({"meta": payload["meta"], "summary": s}, indent=2,
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
