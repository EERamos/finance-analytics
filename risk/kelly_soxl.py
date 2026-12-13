#!/usr/bin/env python3
"""Kelly aplicado a los retornos diarios de la estrategia SOXL (ola 1).

Reutiliza strategies/soxl_timing.py tal cual (coste 10 pb, umbral 5%,
caché local de yfinance, corte 2026-12-11): r_t es el retorno diario de
la equity de la estrategia, incluidos los días en efectivo (r=0) y los
costes en días de ejecución. f = fracción del capital expuesta a la
estrategia, rebalanceada a diario; el resto en efectivo al 0%.
f* maximiza E[log(1+f·r)] EN LA MUESTRA — es un óptimo in-sample sobre
un solo régimen, no una recomendación de tamaño (ver límites en el sitio).
Monte Carlo: bootstrap por bloques de 21 sesiones (preserva rachas),
semilla fija. Análisis/educación — no es asesoramiento de inversión.

Uso: python risk/kelly_soxl.py
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "strategies"))
import soxl_timing as st  # noqa: E402

SEED = 42
HORIZON_DAYS = 1260       # ~5 años de sesiones
BLOCK = 21
N_PATHS = 4000


def growth(r: np.ndarray, f: float) -> float:
    """Crecimiento log medio diario; -inf si alguna pérdida arruina (1+f·r<=0)."""
    x = 1 + f * r
    if np.any(x <= 0):
        return float("-inf")
    return float(np.mean(np.log(x)))


def kelly_fraction(r: np.ndarray, f_max: float = 3.0) -> float:
    """f* por rejilla fina + refinamiento local (g es cóncava en f)."""
    grid = np.linspace(0, f_max, 3001)
    vals = [growth(r, f) for f in grid]
    f0 = float(grid[int(np.argmax(vals))])
    lo, hi = max(0.0, f0 - 0.002), min(f_max, f0 + 0.002)
    for _ in range(60):  # sección dorada sobre la cóncava
        m1 = lo + 0.381966 * (hi - lo)
        m2 = lo + 0.618034 * (hi - lo)
        if growth(r, m1) < growth(r, m2):
            lo = m1
        else:
            hi = m2
    return (lo + hi) / 2


def scaled_stats(r: np.ndarray, dates: pd.DatetimeIndex, f: float) -> dict:
    eq = np.cumprod(1 + f * r)
    eq = np.concatenate([[1.0], eq])
    dd = eq / np.maximum.accumulate(eq) - 1
    years = (dates[-1] - dates[0]).days / 365.25
    return {"f": round(f, 4), "final_multiple": round(float(eq[-1]), 3),
            "cagr_pct": round(float(eq[-1] ** (1 / years) - 1) * 100, 2),
            "max_drawdown_pct": round(float(dd.min()) * 100, 1),
            "growth_log_daily": round(growth(r, f), 6),
            "growth_annualised_pct": round(float(np.exp(252 * growth(r, f)) - 1) * 100, 2)}


def monte_carlo(r: np.ndarray, fractions: list[float]) -> dict:
    """Bootstrap por bloques circulares de 21 sesiones, misma semilla y
    mismos bloques para cada f (comparación pareada)."""
    rng = np.random.default_rng(SEED)
    n = len(r)
    n_blocks = int(np.ceil(HORIZON_DAYS / BLOCK))
    starts = rng.integers(0, n, size=(N_PATHS, n_blocks))
    idx = (starts[:, :, None] + np.arange(BLOCK)) % n
    paths_r = r[idx.reshape(N_PATHS, -1)[:, :HORIZON_DAYS]]  # (paths, días)
    out = {}
    for f in fractions:
        wealth = np.cumprod(1 + f * paths_r, axis=1)
        peak = np.maximum.accumulate(
            np.concatenate([np.ones((N_PATHS, 1)), wealth], axis=1), axis=1)
        dd = np.concatenate([np.ones((N_PATHS, 1)), wealth], axis=1) / peak - 1
        final = wealth[:, -1]
        out[f"{f:.4f}"] = {
            "f": round(f, 4),
            "median_multiple": round(float(np.median(final)), 3),
            "p5_multiple": round(float(np.percentile(final, 5)), 3),
            "p95_multiple": round(float(np.percentile(final, 95)), 3),
            "pct_paths_below_start": round(100 * float((final < 1).mean()), 1),
            "pct_paths_dd_over_50": round(100 * float((dd.min(axis=1) < -0.50).mean()), 1),
            "pct_paths_dd_over_80": round(100 * float((dd.min(axis=1) < -0.80).mean()), 1),
            "pct_paths_ruin_below_10pct": round(100 * float((wealth.min(axis=1) < 0.10).mean()), 2),
            "median_max_dd_pct": round(float(np.median(dd.min(axis=1))) * 100, 1),
        }
    return out


def main() -> int:
    px, source = st.load_prices(refresh=False)
    base = st.run_backtest(px.sort_index(), cost_bp=10.0, vol_entry=0.05)
    equity = base["_equity_daily"]
    r = equity.pct_change().dropna().to_numpy()
    dates = equity.index[1:]
    assert base["summary"]["end"] == "2026-12-11", base["summary"]["end"]

    f_star = kelly_fraction(r)
    fractions = sorted({0.25, 0.5, 1.0, round(f_star, 4),
                        round(f_star / 2, 4), round(f_star / 4, 4)})
    # curva de crecimiento g(f) para la web
    f_grid = [round(0.05 * i, 2) for i in range(0, 41)]  # 0..2
    g_curve = [round(float(np.exp(252 * growth(r, f)) - 1) * 100, 2)
               if np.isfinite(growth(r, f)) else None for f in f_grid]
    # contraste: Kelly sobre buy & hold SOXL (mismo periodo)
    daily = base["_daily"]
    r_bh = daily["SOXL"].pct_change().dropna().to_numpy()
    f_bh = kelly_fraction(r_bh)

    # equity semanal escalada para la gráfica
    weekly = {}
    for f in (0.25, 0.5, 1.0):
        eq = pd.Series(np.concatenate([[1.0], np.cumprod(1 + f * r)]),
                       index=equity.index)
        key = eq.index.isocalendar()
        yw = list(zip(key["year"].astype(int), key["week"].astype(int)))
        keep = [i for i in range(len(eq))
                if i == len(eq) - 1 or yw[i] != yw[i + 1]]
        weekly[f"f{f}"] = [round(float(eq.iloc[i]), 4) for i in keep]
        weekly_dates = [str(eq.index[i].date()) for i in keep]

    payload = {
        "meta": {"source": source, "generated_by": "risk/kelly_soxl.py",
                 "strategy": "SOXL 3 señales, coste 10 pb, umbral 5% (ola 1)",
                 "cutoff": base["summary"]["end"],
                 "start": base["summary"]["start"], "seed": SEED,
                 "mc": {"paths": N_PATHS, "horizon_days": HORIZON_DAYS,
                        "block_days": BLOCK,
                        "method": "bootstrap por bloques circulares de retornos diarios"}},
        "n_days": int(len(r)),
        "pct_days_zero_return_cash": round(100 * float((r == 0).mean()), 1),
        "worst_day_pct": round(100 * float(r.min()), 2),
        "worst_day_date": str(dates[int(np.argmin(r))].date()),
        "best_day_pct": round(100 * float(r.max()), 2),
        "mean_daily_pct": round(100 * float(r.mean()), 4),
        "std_daily_pct": round(100 * float(r.std(ddof=1)), 3),
        "kelly_f_star": round(f_star, 4),
        "kelly_half": round(f_star / 2, 4),
        "kelly_quarter": round(f_star / 4, 4),
        "kelly_buy_hold_soxl_f_star": round(f_bh, 4),
        "scaled_history": [scaled_stats(r, dates, f) for f in fractions],
        "growth_curve": {"f": f_grid, "annualised_growth_pct": g_curve},
        "monte_carlo": monte_carlo(r, fractions),
        "weekly_series": {"dates": weekly_dates, **weekly},
    }
    (ROOT / "docs" / "kelly-data.js").write_text(
        "window.KELLY_DATA = " + json.dumps(payload) + ";\n", encoding="utf-8")
    (ROOT / "outputs" / "kelly_summary.json").write_text(
        json.dumps({k: v for k, v in payload.items() if k != "weekly_series"},
                   indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items()
                      if k not in ("weekly_series", "growth_curve")},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
