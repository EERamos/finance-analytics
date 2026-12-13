"""Carga de datos compartida por los análisis de riesgo (ola 2).

Tickers: SPY, XLP, SOXL, SMH, TLT, IEF y ^VIX (renombrado VIX).
Fuente: yfinance (Yahoo Finance), precios ajustados (auto_adjust=True);
^VIX es un índice (nivel en puntos de volatilidad anualizada %), no un
precio negociable: no tiene dividendos ni ajuste aplicable.
Caché local gitignored: data/cache_risk.csv. Sin red se usa la caché y
se etiqueta como tal. Análisis/educación — no es asesoramiento.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_risk.csv"
TICKERS = ["SPY", "XLP", "SOXL", "SMH", "TLT", "IEF", "^VIX"]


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
        frames[t.replace("^", "")] = close.rename(t.replace("^", ""))
    return pd.concat(frames.values(), axis=1, sort=True).sort_index()


def load_risk_prices(refresh: bool = False) -> tuple[pd.DataFrame, str]:
    if not refresh and CACHE.exists():
        df = pd.read_csv(CACHE, parse_dates=["Date"]).set_index("Date")
        return df.sort_index(), ("caché local de yfinance (Yahoo Finance, "
                                 "precios ajustados); --refresh actualiza")
    try:
        df = fetch_yfinance()
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(CACHE, index_label="Date")
        return df, "yfinance (Yahoo Finance, precios ajustados; ^VIX = nivel del índice)"
    except Exception as e:  # noqa: BLE001
        if CACHE.exists():
            df = pd.read_csv(CACHE, parse_dates=["Date"]).set_index("Date")
            return df.sort_index(), f"caché local (descarga falló: {e})"
        raise RuntimeError(f"Sin datos y sin caché: {e}") from e


def weekly(df: pd.DataFrame) -> pd.DataFrame:
    """Última sesión de cada semana ISO (misma convención que la ola 1)."""
    key = df.index.isocalendar()
    yw = list(zip(key["year"].astype(int), key["week"].astype(int)))
    keep = ~pd.Series(yw, index=df.index).duplicated(keep="last")
    return df[keep.values]


def series_payload(df: pd.DataFrame, cols: list[str], nd: int = 4) -> dict:
    """Series semanales alineadas; None donde el activo aún no existía."""
    wk = weekly(df[cols])
    out = {"dates": [str(x.date()) for x in wk.index]}
    for c in cols:
        out[c.lower()] = [None if pd.isna(v) else round(float(v), nd)
                          for v in wk[c]]
    return out


def write_js(name: str, var: str, payload: dict) -> None:
    import json
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "outputs").mkdir(exist_ok=True)
    (ROOT / "docs" / f"{name}-data.js").write_text(
        f"window.{var} = " + json.dumps(payload) + ";\n", encoding="utf-8")
    summary = {k: v for k, v in payload.items() if k != "series"}
    (ROOT / "outputs" / f"{name}_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
