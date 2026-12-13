#!/usr/bin/env python3
"""Descarga/caché ola 14: FRED (CSV público sin clave, serie a serie).

Hogar (trimestral salvo DSPI mensual): TDSP/MDSP (servicio de deuda
total/hipotecaria, % del ingreso disponible), DRSFRMACBS/DRCLACBS
(morosidad hipotecaria unifamiliar / tarjetas, % de saldos),
HHMSDODNS (hipotecas 1-4 familias de hogares, millones USD, Z.1),
DSPI (ingreso personal disponible, miles de millones USD SAAR),
HDTGPDUSQ163N (deuda de hogares % PIB), USREC (NBER ex post).
Manufactura (mensual): IPMAN (producción industrial manufacturera),
TCU (utilización de capacidad total), CUMFNS (manufacturera),
DGORDER (pedidos nuevos de bienes duraderos, millones USD).
Carry MXN (mensual salvo DEXMXUS diario): IR3TIB01MXM156N /
IR3TIB01USM156N (interbancario 3m OCDE México/EE. UU.),
IRLTLT01MXM156N / IRLTLT01USM156N (largo plazo OCDE),
DEXMXUS (MXN por USD, H.10).
Verificado 2026-12-13 serie a serie: todas responden; NAPM (ISM
manufacturero en FRED) FALLA (serie retirada), así que la sección
LV usa IPMAN/TCU/DGORDER como proxies, sin fingir un ISM.
El CSV multi-serie agota el timeout (olas 11-13): una petición/serie.
Caché gitignored data/cache_fred_wave14.csv. Sin red ni caché falla
en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave14.csv"
SERIES = ["TDSP", "MDSP", "DRSFRMACBS", "DRCLACBS", "HHMSDODNS",
          "DSPI", "HDTGPDUSQ163N", "USREC", "IPMAN", "TCU", "CUMFNS",
          "DGORDER", "IR3TIB01MXM156N", "IR3TIB01USM156N",
          "IRLTLT01MXM156N", "IRLTLT01USM156N", "DEXMXUS"]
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


def load_fred14(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 14 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
