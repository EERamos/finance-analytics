#!/usr/bin/env python3
"""Refresca caché de precios yfinance y re-corre el checker SOXL.
Uso: .venv/bin/python tools/refresh_markets.py"""
import subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"strategies"))
from soxl_timing import load_prices
px,src=load_prices(refresh=True)
print(f"Precios: {px.index.min().date()} a {px.index.max().date()} · {src}")
subprocess.run([sys.executable,str(ROOT/"tools/soxl_weekly_check.py"),"--no-refresh"],check=True)
