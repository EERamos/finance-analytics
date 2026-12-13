#!/usr/bin/env python3
"""Descarga/caché ola 11: FRED (CSV público sin clave) + FINRA margin.

FRED mensual: UNRATE, PAYEMS, SAHMREALTIME, USREC, HOUST, PERMIT,
UMCSENT. FRED semanal: ICSA, MORTGAGE30US. Peticiones separadas por
frecuencia (mezclarlas devuelve ZIP, comprobado olas 8-10).
FINRA: XLSX público gratuito de margin statistics (saldos deudores en
cuentas de margen, $ millones, mensual); se parsea con la stdlib
(zip+xml, sin openpyxl). Cachés gitignored data/cache_fred_wave11.csv
y data/cache_finra_margin.csv. Sin red ni caché falla en voz alta;
nunca se inventan datos.
"""
from __future__ import annotations
import io, re, shutil, subprocess, urllib.request, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave11.csv"
FINRA_CACHE = ROOT / "data" / "cache_finra_margin.csv"
MONTHLY = ["UNRATE", "PAYEMS", "SAHMREALTIME", "USREC", "HOUST",
           "PERMIT", "UMCSENT"]
WEEKLY = ["ICSA", "MORTGAGE30US"]
ALL = MONTHLY + WEEKLY
BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
FINRA_URL = ("https://www.finra.org/sites/default/files/2021-03/"
             "margin-statistics.xlsx")
SOURCE = ("FRED (Federal Reserve Bank of St. Louis) vía fredgraph.csv "
          "(consultado 2026-12-13)")
FINRA_SOURCE = ("FINRA margin statistics, XLSX público gratuito "
                "(consultado 2026-12-13; saldos en $ millones)")


def _curl(url: str, binary: bool = False, ua: bool = False):
    if shutil.which("curl"):
        cmd = ["curl", "-sL", "--fail", "--max-time", "120"]
        if ua:
            cmd += ["-A", "Mozilla/5.0"]
        out = subprocess.run(
            cmd + [url],
            capture_output=True, timeout=130, check=True).stdout
    else:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            out = resp.read()
    return out if binary else out.decode("utf-8")


def _fetch(url: str) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(_curl(url)), index_col=0,
                       parse_dates=True, na_values=["."])


def load_fred11(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    # una petición por serie: el CSV multi-serie agota el timeout
    # de FRED (comprobado 2026-12-13, curl exit 28 con 3 y 7 series;
    # las individuales responden en ~10 s)
    frames = [_fetch(BASE + m + "&cosd=1948-01-01") for m in MONTHLY]
    frames += [_fetch(BASE + w) for w in WEEKLY]
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in ALL):
        raise RuntimeError("descarga FRED ola 11 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]


def parse_finra_xlsx(raw: bytes) -> pd.DataFrame:
    """Parsea el XLSX de FINRA (inlineStr + valores) sin dependencias."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in root.findall(".//m:sheetData/m:row", ns):
        cells = {}
        for c in row.findall("m:c", ns):
            col = re.match(r"([A-Z]+)", c.get("r")).group(1)
            t = c.find(".//m:t", ns)
            v = c.find("m:v", ns)
            cells[col] = (t.text if t is not None
                          else (v.text if v is not None else None))
        rows.append(cells)
    header, data = rows[0], rows[1:]
    if "Debit Balances" not in (header.get("B") or ""):
        raise RuntimeError(f"cabecera FINRA inesperada: {header}")
    recs = []
    for r in data:
        if r.get("A") and r.get("B"):
            recs.append({"date": pd.Period(r["A"], "M").to_timestamp("M"),
                         "debit_musd": float(r["B"]),
                         "free_cash_musd": float(r["C"]) if r.get("C") else float("nan"),
                         "free_margin_musd": float(r["D"]) if r.get("D") else float("nan")})
    df = pd.DataFrame(recs).set_index("date").sort_index()
    if df.empty or df["debit_musd"].notna().sum() < 100:
        raise RuntimeError("FINRA margin: datos insuficientes")
    return df


def load_finra(refresh: bool = False) -> pd.DataFrame:
    if FINRA_CACHE.exists() and not refresh:
        return pd.read_csv(FINRA_CACHE, index_col=0, parse_dates=True)
    df = parse_finra_xlsx(_curl(FINRA_URL, binary=True, ua=True))
    FINRA_CACHE.parent.mkdir(exist_ok=True)
    df.to_csv(FINRA_CACHE)
    return df


def monthly(s: pd.Series) -> pd.Series:
    """Serie FRED mensual (día 1) -> índice fin de mes, sin huecos."""
    s = s.dropna().copy()
    s.index = s.index.to_period("M").to_timestamp("M")
    return s[~s.index.duplicated(keep="last")].sort_index()


def spy_monthly(prices: pd.DataFrame) -> pd.Series:
    """SPY cierre de fin de mes; excluye el mes parcial en curso."""
    px = prices["SPY"].dropna().resample("ME").last().dropna()
    return px[px.index <= pd.Timestamp("2026-11-30")]


def forward_by_regime(regime: pd.Series, spy: pd.Series,
                      months: int = 12) -> list:
    """SPY forward `months` mediano/media por régimen (rezagado 1 mes:
    el dato macro de un mes se conoce el siguiente; solapado)."""
    fwd = (spy.shift(-months) / spy - 1) * 100
    df = pd.DataFrame({"regime": regime.shift(1), "fwd": fwd}).dropna()
    out = []
    for name, g in df.groupby("regime", sort=False):
        out.append({"regime": str(name), "months": int(len(g)),
                    "spy_fwd_median_pct": round(float(g["fwd"].median()), 2),
                    "spy_fwd_mean_pct": round(float(g["fwd"].mean()), 2),
                    "pct_positive": round(float((g["fwd"] > 0).mean()) * 100, 1)})
    return out


def pctile(s: pd.Series, value: float) -> float:
    s = s.dropna()
    return round(float((s <= value).mean()) * 100, 1)
