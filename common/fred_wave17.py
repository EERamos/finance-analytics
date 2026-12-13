#!/usr/bin/env python3
"""Descarga/caché ola 17: FRED (CSV público sin clave, serie a serie).

Crédito al consumo (mensual, millones USD salvo DSPI): REVOLSL
(revolving, tarjetas), NONREVSL (no revolving: auto, estudiantil,
personal), TOTALSL (total; debe ≈ REVOLSL+NONREVSL), SLOAS
(préstamos estudiantiles en propiedad/titulizados) y MVLOAS
(préstamos de vehículo en propiedad/titulizados) como proxies de
composición dentro del no revolving; DSPI ingreso personal
disponible mensual (miles de millones USD SAAR) para escalar.
Morosidad trimestral (% de saldos, bancos comerciales): DRCLACBS
tarjetas y DRALACBS todos los préstamos (enlace con la sección LIV
de la ola 14). Beneficios corporativos trimestrales (miles de
millones USD SAAR): CP (antes de impuestos, con IVA/CCAdj),
CPATAX (después de impuestos), GDP y GDI (ingreso interno bruto)
para cuotas de beneficio. Verificado 2026-12-13 serie a serie (ver
AUDIT.md ola 17); el CSV multi-serie agota el timeout (olas 11-16):
una petición por serie. Caché gitignored
data/cache_fred_wave17.csv. Sin red ni caché falla en voz alta;
nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave17.csv"
SERIES = ["REVOLSL", "NONREVSL", "TOTALSL", "SLOAS", "MVLOAS",
          "DSPI", "DRCLACBS", "DRALACBS", "CP", "CPATAX", "GDP",
          "GDI"]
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


def load_fred17(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 17 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
