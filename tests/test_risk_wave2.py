"""Tests ola 2: episodios de drawdown, correlaciones, prima de volatilidad.
Sintético con valores conocidos + cordura sobre datos reales en caché.
Ejecutar: .venv/bin/python tests/test_risk_wave2.py  (o pytest)
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "risk"))
from drawdowns import episodes, analyse as dd_analyse  # noqa: E402
from correlations import analyse as corr_analyse, WINDOWS  # noqa: E402
from vol_premium import realized_vol, forward_realized_vol, analyse as vol_analyse  # noqa: E402
from risk_data import CACHE  # noqa: E402


def test_episodes_known_path():
    # 100 → 50 (−50%, necesita +100%) → 100 recupera → 120 → 90 abierto
    idx = pd.bdate_range("2020-01-01", periods=6)
    p = pd.Series([100.0, 80.0, 50.0, 75.0, 100.0, 90.0], index=idx)
    eps = episodes(p)
    assert len(eps) == 2
    e = eps[0]
    assert e["depth_pct"] == -50.0 and e["recovered"]
    assert e["gain_needed_from_trough_pct"] == 100.0
    assert e["trough_date"] == str(idx[2].date())
    assert e["recovery_date"] == str(idx[4].date())
    assert e["sessions_underwater"] == 4
    assert not eps[1]["recovered"] and eps[1]["depth_pct"] == -10.0


def test_episodes_monotonic_no_drawdown():
    idx = pd.bdate_range("2020-01-01", periods=5)
    assert episodes(pd.Series([1.0, 2, 3, 4, 5], index=idx)) == []


def test_realized_vol_known():
    # retornos log alternos ±1% => stdev conocida (ddof=1)
    idx = pd.bdate_range("2020-01-01", periods=30)
    logret = np.tile([0.01, -0.01], 15)
    p = pd.Series(100 * np.exp(np.cumsum(logret)), index=idx)
    rv = realized_vol(p, win=21).dropna()
    expected = pd.Series(logret[1:]).rolling(21).std().iloc[-1] * np.sqrt(252) * 100
    assert abs(rv.iloc[-1] - expected) < 1e-9
    assert 15 < rv.iloc[-1] < 17  # ~1% diario ≈ 15.9% anualizado
    fwd = forward_realized_vol(p, win=21)
    # la RV futura en t es la RV trailing en t+21 (sin inventar datos)
    assert abs(fwd.iloc[0] - realized_vol(p, 21).iloc[21]) < 1e-9
    assert fwd.iloc[-1] != fwd.iloc[-1] or np.isnan(fwd.iloc[-1])


def test_correlation_synthetic():
    rng = np.random.default_rng(3)
    idx = pd.bdate_range("2015-01-01", periods=800)
    spy_ret = rng.normal(0.0004, 0.01, len(idx))
    px = pd.DataFrame(index=idx)
    px["SPY"] = 100 * np.exp(np.cumsum(spy_ret))
    px["XLP"] = 100 * np.exp(np.cumsum(0.5 * spy_ret + rng.normal(0, 0.004, len(idx))))
    px["SMH"] = px["SPY"] * 2
    px["SOXL"] = 100 * np.exp(np.cumsum(3 * spy_ret))
    px["TLT"] = 100 * np.exp(np.cumsum(-0.3 * spy_ret + rng.normal(0, 0.003, len(idx))))
    px["IEF"] = px["TLT"]
    r = corr_analyse(px)
    assert r["pairs"]["SMH"]["full_corr"] > 0.99
    assert r["pairs"]["TLT"]["full_corr"] < 0
    assert set(r["windows"]) == set(WINDOWS)
    s = r["series"]
    assert all(len(s[k]) == len(s["dates"]) for k in s)


def test_real_data_if_cached():
    if not CACHE.exists():
        print("SKIP real-data (sin caché; ejecuta risk/drawdowns.py --refresh)")
        return
    px = pd.read_csv(CACHE, parse_dates=["Date"]).set_index("Date").sort_index()
    dd = dd_analyse(px)
    spy, soxl = dd["assets"]["SPY"], dd["assets"]["SOXL"]
    # hechos históricos estables (precios ajustados, cierres)
    assert -58 < spy["max_drawdown_pct"] < -52          # GFC ≈ −55%
    assert spy["worst_episodes"][0]["trough_date"] == "2009-03-09"
    assert spy["longest_episode"]["peak_date"] == "2000-03-24"  # dot-com
    assert soxl["max_drawdown_pct"] < -85               # 2021–22 ≈ −90%
    assert soxl["start"] == "2010-03-11"                # no cubre 2008
    co = corr_analyse(px)
    assert co["windows"]["gfc"]["assets"]["SOXL"] is None   # no existía
    assert co["windows"]["gfc"]["assets"]["TLT"]["return_pct"] > 0
    assert co["windows"]["y2022"]["assets"]["TLT"]["return_pct"] < -15
    assert co["windows"]["covid"]["assets"]["XLP"]["corr_vs_spy"] > 0.8
    assert co["covid_spy_peak"] == "2020-02-19"
    assert co["covid_spy_trough"] == "2020-03-23"
    vo = vol_analyse(px)
    assert vo["premium_expost"]["median"] > 0
    assert 70 < vo["premium_expost"]["pct_time_positive"] < 95
    assert vo["premium_expost"]["min"] < -40            # cola COVID
    assert vo["soxl_rv"]["median"] > 3 * vo["spy_rv_same_window_median"]
    assert vo["end"] == vo["cutoff"]                    # sin truncar por huecos
    for res in (dd, co, vo):
        s = res["series"]
        assert all(len(s[k]) == len(s["dates"]) for k in s)
        for k, vals in s.items():
            if k != "dates":
                assert all(v is None or np.isfinite(v) for v in vals), k


if __name__ == "__main__":
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_"):
            fn(); print(f"OK {name}")
    print("Todos los tests pasaron.")
