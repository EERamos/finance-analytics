#!/usr/bin/env python3
"""Descarga/caché ola 13: FRED (CSV público sin clave, serie a serie).

Mensual: LNS12300060 (EPOP 25-54), CIVPART (participación), JTSQUR
(quits JOLTS), JTSJOR (vacantes JOLTS), CES0500000003 (salario medio
por hora), BUSLOANS (préstamos C&I), UNRATE, USREC (NBER ex post).
Trimestral: ECIALLCIV (ECI coste laboral total civil, índice),
DRTSCILM/DRTSCIS (SLOOS: % neto de bancos que endurecen C&I grandes/
medianas y pequeñas). Diario: DGS10 (10 años Tesoro).
Verificado 2026-12-13 serie a serie: todas responden; GOLDAMGBD228NLBM
(oro LBMA en FRED) FALLA (serie retirada), por eso el oro de la
sección LII viene de yfinance GC=F, etiquetado como futuro.
El CSV multi-serie agota el timeout (olas 11-12): una petición/serie.
Caché gitignored data/cache_fred_wave13.csv. Sin red ni caché falla
en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave13.csv"
SERIES = ["LNS12300060", "CIVPART", "JTSQUR", "JTSJOR",
          "CES0500000003", "BUSLOANS", "UNRATE", "USREC",
          "ECIALLCIV", "DRTSCILM", "DRTSCIS", "DGS10"]
BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
SOURCE = ("FRED (Federal Reserve Bank of St. Louis) vía fredgraph.csv, "
          "serie a serie (consultado 2026-12-13)")


def _curl(url: str) -> str:
    if shutil.which("curl"):
        return subprocess.run(
            ["curl", "-sL", "--fail", "--max-time", "120", url],
            capture_output=True, timeout=130, check=True).stdout.decode()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read().decode()


def _fetch(series_id: str) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(_curl(BASE + series_id)),
                       index_col=0, parse_dates=True, na_values=["."])


def load_fred13(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 13 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
