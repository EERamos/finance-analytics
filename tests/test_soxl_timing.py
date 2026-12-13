"""Tests: lógica de señales (sintético) + cordura sobre datos reales en caché.
Ejecutar: .venv/bin/python -m pytest tests/ -q   o   .venv/bin/python tests/test_soxl_timing.py
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "strategies"))
from soxl_timing import indicators, weekly_signals, run_backtest, CACHE  # noqa: E402
from sector_rotation import analyse  # noqa: E402


def synthetic(smh_slope=0.002, spy_slope=0.0005, soxl_vol=0.01, n=400):
    idx = pd.bdate_range("2020-01-01", periods=n)
    rng = np.random.default_rng(7)
    smh = 100 * np.exp(np.cumsum(np.full(n, smh_slope)))
    spy = 100 * np.exp(np.cumsum(np.full(n, spy_slope)))
    soxl = 10 * np.exp(np.cumsum(rng.normal(0, soxl_vol, n)))
    return pd.DataFrame({"SOXL": soxl, "SMH": smh, "SPY": spy,
                         "XLP": spy, "XLK": smh}, index=idx)


def test_entry_when_trend_and_calm():
    w = weekly_signals(indicators(synthetic()))
    assert w["entry"].iloc[-1], "SMH>MM200, lidera a SPY y SOXL calmado => entrada"
    assert not w["exit"].iloc[-1]


def test_no_entry_when_smh_below_ma200():
    px = synthetic()
    px.loc[px.index[-30:], "SMH"] *= np.linspace(1, 0.6, 30)  # desplome
    w = weekly_signals(indicators(px))
    assert not w["entry"].iloc[-1]
    assert w["exit"].iloc[-1], "SMH bajo MM200 (y/o -10% semanal) => salida"


def test_no_entry_when_soxl_too_wild():
    w = weekly_signals(indicators(synthetic(soxl_vol=0.09)))
    assert not w["entry"].iloc[-1], "mov. diario medio >5% bloquea la entrada"


def test_backtest_synthetic_sane():
    r = run_backtest(synthetic(), cost_bp=10)
    eq = r["_equity_daily"]
    assert np.isfinite(eq).all() and (eq > 0).all()
    assert eq.index.is_monotonic_increasing
    assert abs(r["summary"]["strategy"]["final_multiple"]
               - round(float(eq.iloc[-1]), 3)) < 0.01
    assert 0 <= r["summary"]["time_in_market_pct"] <= 100


def test_costs_reduce_equity():
    px = synthetic()
    cheap = run_backtest(px, cost_bp=0)["summary"]["strategy"]["final_multiple"]
    dear = run_backtest(px, cost_bp=50)["summary"]["strategy"]["final_multiple"]
    assert dear <= cheap


def test_real_data_if_cached():
    if not CACHE.exists():
        print("SKIP real-data (sin caché; ejecuta strategies/soxl_timing.py)")
        return
    px = pd.read_csv(CACHE, parse_dates=["Date"]).set_index("Date").sort_index()
    r = run_backtest(px, cost_bp=10)
    s = r["summary"]
    assert s["n_entries"] >= 5 and s["strategy"]["max_drawdown_pct"] < 0
    assert abs(r["series"]["strategy"][-1]
               - s["strategy"]["final_multiple"]) < 0.05
    dates = pd.to_datetime(r["series"]["dates"])
    assert dates.is_monotonic_increasing
    sec = analyse(px)
    assert 0 <= sec["ratio_percentile"] <= 100
    assert sec["XLP"]["multiple"] > 0 and sec["XLK"]["multiple"] > 0


if __name__ == "__main__":
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_"):
            fn(); print(f"OK {name}")
    print("Todos los tests pasaron.")
