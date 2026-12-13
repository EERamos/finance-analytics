#!/usr/bin/env python3
"""Descarga/caché ola 16: FRED (CSV público sin clave, serie a serie).

Productividad: OPHNFB (producción real por hora, sector empresarial
no agrícola, trimestral), ULCNFB (coste laboral unitario), COMPNFB
(compensación nominal por hora) y COMPRNFB (compensación real por
hora). Dinero/liquidez: M2SL (M2 mensual), WALCL (activos totales
de la Fed, semanal, millones USD), WRESBAL (saldos de reservas,
semanal, millones USD) y RRPONTSYD (repo inverso ON, diario, miles
de millones USD). Vivienda: CSUSHPISA (Case-Shiller nacional,
mensual), DSPI (ingreso personal disponible, mensual SAAR), MSPUS
(precio mediano de venta, trimestral USD), MEHOINUSA672N (ingreso
mediano del hogar, anual USD), CUSR0000SEHA (IPC alquiler) y
CUSR0000SEHC (IPC OER, alquiler equivalente del propietario).
Internacional: IRLTLT01DEM156N / IRLTLT01JPM156N / IRLTLT01USM156N
(rendimiento 10a OCDE mensual DE/JP/US) e IR3TIB01DEM156N /
IR3TIB01JPM156N / IR3TIB01USM156N (interbancario 3m OCDE, coste de
cobertura). CPIAUCSL para inflación. Verificado 2026-12-13 serie a
serie (ver AUDIT.md ola 16); el CSV multi-serie agota el timeout
(olas 11-15): una petición por serie. Caché gitignored
data/cache_fred_wave16.csv. Sin red ni caché falla en voz alta;
nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave16.csv"
SERIES = ["OPHNFB", "ULCNFB", "COMPNFB", "COMPRNFB", "M2SL", "WALCL",
          "WRESBAL", "RRPONTSYD", "CSUSHPISA", "DSPI", "MSPUS",
          "MEHOINUSA672N", "CUSR0000SEHA", "CUSR0000SEHC",
          "IRLTLT01DEM156N", "IRLTLT01JPM156N", "IRLTLT01USM156N",
          "IR3TIB01DEM156N", "IR3TIB01JPM156N", "IR3TIB01USM156N",
          "CPIAUCSL"]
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


def load_fred16(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 16 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
