#!/usr/bin/env python3
"""Descarga/caché FRED compartida (ola 9), CSV público sin clave.

Series diarias y mensuales en peticiones separadas: mezclar
frecuencias en una sola hace que FRED devuelva ZIP (ola 8). FRED
frena a urllib y responde a curl (comprobado ola 8): curl si existe.
Caché gitignored data/cache_fred_wave9.csv. Sin red ni caché falla
en voz alta; nunca se inventan datos.
Nota de licencia: las series ICE BofA OAS (BAML*) solo se sirven
con ~3 años de historia en fredgraph.csv (comprobado 2026-12-13
con cosd=1996: empieza 2023-12-12). Quien las use debe declararlo.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave9.csv"
DAILY = ["DTB3", "BAA10Y", "AAA10Y", "BAMLH0A0HYM2", "BAMLC0A0CM",
         "BAMLC0A4CBBB", "BAMLH0A3HYC"]
MONTHLY = ["TB3MS", "CPIAUCSL"]
ALL = DAILY + MONTHLY
BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
SOURCE = ("FRED (Federal Reserve Bank of St. Louis) vía fredgraph.csv "
          "(consultado 2026-12-13)")


def _fetch(url: str) -> pd.DataFrame:
    if shutil.which("curl"):
        text = subprocess.run(
            ["curl", "-sL", "--fail", "--max-time", "120", url],
            capture_output=True, text=True, timeout=130,
            check=True).stdout
    else:
        with urllib.request.urlopen(urllib.request.Request(url),
                                    timeout=120) as resp:
            text = resp.read().decode("utf-8")
    return pd.read_csv(io.StringIO(text), index_col=0, parse_dates=True,
                       na_values=["."])


def load_fred(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    # Tres peticiones: mezclar frecuencias devuelve ZIP, y mezclar
    # series ICE BofA con otras también (comprobado 2026-12-13).
    frames = [_fetch(BASE + "DTB3,BAA10Y,AAA10Y&cosd=1954-01-01"),
              _fetch(BASE + ",".join(DAILY[3:])),
              _fetch(BASE + ",".join(MONTHLY) + "&cosd=1934-01-01")]
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in ALL):
        raise RuntimeError("descarga FRED vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]


def series_stats(s: pd.Series) -> dict:
    s = s.dropna()
    cur = float(s.iloc[-1])
    return {"start": str(s.index[0].date()), "end": str(s.index[-1].date()),
            "obs": int(len(s)), "current_pct": round(cur, 3),
            "median_pct": round(float(s.median()), 3),
            "mean_pct": round(float(s.mean()), 3),
            "min_pct": round(float(s.min()), 3),
            "min_date": str(s.idxmin().date()),
            "max_pct": round(float(s.max()), 3),
            "max_date": str(s.idxmax().date()),
            "percentile": round(float((s <= cur).mean()) * 100, 1),
            "pct_negative": round(float((s < 0).mean()) * 100, 1)}
