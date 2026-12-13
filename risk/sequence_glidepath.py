#!/usr/bin/env python3
"""XXVII. Riesgo de secuencia y glidepaths — MODELO etiquetado.

Sin datos de mercado: dos activos lognormales correlacionados
(acciones μ5%/σ17%, bonos μ1.5%/σ6%, ρ=0.1, todo real) y retiro fijo
al inicio de cada año sobre capital genérico 100. Glidepaths:
estático 100/60/40% acciones, decreciente 80→40 y creciente 40→80
(lineal en el horizonte). Mismos shocks para cada glidepath
(pareado). PRNG mulberry32+Box-Muller idéntico en Python y JS
(reutiliza risk/withdrawal_mc.py), semilla 20261214.
Además, ilustración determinista de secuencia: el mismo conjunto de
retornos en distinto orden da el mismo terminal sin retiros y muy
distinto con retiros. No modela impuestos, pensión ni gasto flexible.
Uso: .venv/bin/python risk/sequence_glidepath.py
"""
from __future__ import annotations
import math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "risk"))
from common.market_data import write_js, write_json  # noqa: E402
from withdrawal_mc import Mulberry32  # noqa: E402

SEED = 20261214
PATHS = 4000
MU_E, SIG_E, MU_B, SIG_B, RHO = 0.05, 0.17, 0.015, 0.06, 0.1
GLIDEPATHS = {"eq100": ("100% acciones", 1.0, 1.0),
              "eq60": ("Estático 60/40", 0.6, 0.6),
              "eq40": ("Estático 40/60", 0.4, 0.4),
              "down": ("Decreciente 80→40", 0.8, 0.4),
              "up": ("Creciente 40→80", 0.4, 0.8)}


def weight(key: str, year: int, years: int) -> float:
    """Peso en acciones en el año `year` (1..years), lineal inicio→fin."""
    _, w0, w1 = GLIDEPATHS[key]
    if years <= 1:
        return w0
    return w0 + (w1 - w0) * (year - 1) / (years - 1)


def shocks(paths: int = PATHS, years: int = 30, seed: int = SEED):
    """z_e, z_b correlacionados por trayectoria/año (orden fijo JS=Python)."""
    rng = Mulberry32(seed)
    out = []
    for _ in range(paths):
        path = []
        for _ in range(years):
            z1, z2 = rng.normal(), rng.normal()
            path.append((z1, RHO * z1 + math.sqrt(1 - RHO ** 2) * z2))
        out.append(path)
    return out


def simulate(key: str, withdrawal_rate: float, years: int, sh) -> dict:
    drift_e = math.log1p(MU_E) - 0.5 * SIG_E ** 2
    drift_b = math.log1p(MU_B) - 0.5 * SIG_B ** 2
    w_amt = withdrawal_rate * 100.0
    finals, ruined, fan_cols = [], 0, [[100.0] * len(sh)]
    balances = [100.0] * len(sh)
    alive = [True] * len(sh)
    for yr in range(1, years + 1):
        we = weight(key, yr, years)
        nxt = []
        for i, bal in enumerate(balances):
            if not alive[i]:
                nxt.append(0.0); continue
            bal -= w_amt
            if bal < 0:
                alive[i] = False; ruined += 1; nxt.append(0.0); continue
            ze, zb = sh[i][yr - 1]
            r = we * (math.exp(drift_e + SIG_E * ze) - 1) + \
                (1 - we) * (math.exp(drift_b + SIG_B * zb) - 1)
            nxt.append(bal * (1 + r))
        balances = nxt
        fan_cols.append(list(balances))
    finals = sorted(balances)
    pct = lambda p: finals[min(len(finals) - 1, int(p * len(finals)))]  # noqa: E731
    fan = {name: [round(sorted(col)[min(len(col) - 1, int(p * len(col)))], 2)
                  for col in fan_cols]
           for name, p in [("p10", 0.10), ("p50", 0.50), ("p90", 0.90)]}
    return {"key": key, "label": GLIDEPATHS[key][0],
            "withdrawal_rate_pct": round(withdrawal_rate * 100, 2),
            "years": years,
            "success_pct": round(100 * (1 - ruined / len(sh)), 1),
            "median_final": round(pct(0.50), 1),
            "p10_final": round(pct(0.10), 1), "p90_final": round(pct(0.90), 1),
            "fan": fan}


def sequence_demo() -> dict:
    """Mismo conjunto de 30 retornos, tres órdenes, con/sin retiro 4/año."""
    rets = [-0.30, -0.20] + [0.08] * 28
    orders = {"bad_first": rets, "good_first": list(reversed(rets)),
              "constant": [(math.prod(1 + r for r in rets)) ** (1 / 30) - 1] * 30}
    out = {}
    for name, seq in orders.items():
        bal_w, bal_n, ruined_yr = 100.0, 100.0, None
        path = [100.0]
        for i, r in enumerate(seq, 1):
            bal_n *= (1 + r)
            if ruined_yr is None:
                bal_w -= 4.0
                if bal_w < 0:
                    ruined_yr, bal_w = i, 0.0
                else:
                    bal_w *= (1 + r)
            path.append(round(bal_w, 2))
        out[name] = {"final_with_withdrawal": round(bal_w, 2),
                     "final_no_withdrawal": round(bal_n, 2),
                     "ruin_year": ruined_yr, "path": path}
    return {"returns": "−30%, −20%, luego +8% × 28 años (mismo conjunto)",
            "withdrawal_per_year": 4, "orders": out}


def main() -> None:
    sh = shocks()
    base = {k: simulate(k, 0.04, 30, sh) for k in GLIDEPATHS}
    grid = []
    for wr in (0.03, 0.035, 0.04, 0.045, 0.05):
        for k in GLIDEPATHS:
            r = simulate(k, wr, 30, sh)
            grid.append({x: r[x] for x in ("key", "withdrawal_rate_pct",
                                           "success_pct", "median_final",
                                           "p10_final", "p90_final")})
    payload = {
        "meta": {"model": "lognormal real 2 activos, retiro al inicio de año, "
                          "sin impuestos/pensión/gasto flexible",
                 "mu_equity_pct": 5, "sigma_equity_pct": 17,
                 "mu_bond_pct": 1.5, "sigma_bond_pct": 6, "rho": RHO,
                 "paths": PATHS, "seed": SEED,
                 "defaults": {"withdrawal_rate_pct": 4, "years": 30}},
        "base": {k: {x: v for x, v in r.items() if x != "fan"}
                 for k, r in base.items()},
        "base_fans": {k: base[k]["fan"] for k in ("eq60", "down", "up")},
        "grid": grid, "sequence_demo": sequence_demo(),
    }
    write_js(ROOT / "docs/glidepath-data.js", "GLIDEPATH_DATA", payload)
    write_json(ROOT / "outputs/glidepath_summary.json", payload)
    for k, r in base.items():
        print(k, "éxito", r["success_pct"], "% mediana", r["median_final"])
    print("secuencia:", {k: v["final_with_withdrawal"]
                          for k, v in payload["sequence_demo"]["orders"].items()})


if __name__ == "__main__":
    main()
