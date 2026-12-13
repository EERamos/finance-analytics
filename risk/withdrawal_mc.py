#!/usr/bin/env python3
"""Monte Carlo de retiro (ola 5) — MODELO etiquetado, sin datos de mercado.

Todo en términos reales (la inflación ya está descontada de los
retornos): capital inicial genérico 100, retiro anual fijo W = tasa ×
capital inicial al INICIO de cada año, luego el resto crece con
retorno lognormal: ln(1+R) ~ N(ln(1+mu) - sigma^2/2, sigma^2), de modo
que E[1+R] = 1+mu. Éxito = poder pagar todos los retiros del horizonte
(el capital final puede ser ~0). No modela impuestos, comisiones,
pensiones, vivienda, longevidad ni ajuste de gasto: es aritmética de
secuencia de retornos, no un plan de retiro.
El PRNG (mulberry32 + Box-Muller) es idéntico en Python y en el JS del
sitio, así que el navegador reproduce estas cifras con la misma
semilla (validado en tests/validate_wave5.js).

Uso: python risk/withdrawal_mc.py
"""
from __future__ import annotations
import math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "common"))
from market_data import write_js, write_json  # noqa: E402

SEED = 20261213
PATHS = 4000


class Mulberry32:
    """PRNG mulberry32, bit a bit igual que la versión JS (uint32)."""
    def __init__(self, seed: int):
        self.a = seed & 0xFFFFFFFF

    def random(self) -> float:
        self.a = (self.a + 0x6D2B79F5) & 0xFFFFFFFF
        t = self.a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    def normal(self) -> float:  # Box-Muller (coseno), como en JS
        u = max(self.random(), 1e-12)
        v = self.random()
        return math.sqrt(-2.0 * math.log(u)) * math.cos(2.0 * math.pi * v)


def simulate(mu: float, sigma: float, withdrawal_rate: float, years: int,
             paths: int = PATHS, seed: int = SEED, initial: float = 100.0) -> dict:
    """Devuelve éxito, percentiles finales y abanico anual p10/p50/p90."""
    rng = Mulberry32(seed)
    w = withdrawal_rate * initial
    drift = math.log1p(mu) - 0.5 * sigma * sigma
    fan = [[initial] * paths]  # saldos tras retiro+crecimiento, por año
    balances = [initial] * paths
    ruined_at = [None] * paths
    for yr in range(1, years + 1):
        nxt = []
        for i, bal in enumerate(balances):
            z = rng.normal()  # se consume siempre: flujo idéntico al JS
            if ruined_at[i] is not None:
                nxt.append(0.0); continue
            bal -= w
            if bal < 0:
                ruined_at[i] = yr; nxt.append(0.0); continue
            nxt.append(bal * math.exp(drift + sigma * z))
        balances = nxt
        fan.append(list(balances))
    finals = sorted(balances)
    pct = lambda p: finals[min(paths - 1, int(p * paths))]  # noqa: E731
    fan_pct = {}
    for name, p in [("p10", 0.10), ("p25", 0.25), ("p50", 0.50),
                    ("p75", 0.75), ("p90", 0.90)]:
        fan_pct[name] = [round(sorted(col)[min(paths - 1, int(p * paths))], 2)
                         for col in fan]
    success = sum(1 for r in ruined_at if r is None)
    ruin_years = [r for r in ruined_at if r is not None]
    return {
        "mu_pct": round(100 * mu, 2), "sigma_pct": round(100 * sigma, 1),
        "withdrawal_rate_pct": round(100 * withdrawal_rate, 2),
        "years": years, "paths": paths, "seed": seed,
        "success_pct": round(100 * success / paths, 1),
        "median_final": round(pct(0.50), 1), "p10_final": round(pct(0.10), 1),
        "p90_final": round(pct(0.90), 1),
        "median_ruin_year": (sorted(ruin_years)[len(ruin_years) // 2]
                             if ruin_years else None),
        "fan": fan_pct,
    }


def main() -> None:
    base = simulate(0.05, 0.15, 0.04, 30)
    grid = []
    for wr in (0.03, 0.035, 0.04, 0.045, 0.05):
        r = simulate(0.05, 0.15, wr, 30)
        grid.append({k: r[k] for k in ("withdrawal_rate_pct", "success_pct",
                                       "median_final", "p10_final")})
    # fragilidad: mu y sigma alrededor de la base (retiro 4%, 30 años)
    sens = []
    for mu, sg in [(0.03, 0.15), (0.04, 0.15), (0.05, 0.15), (0.06, 0.15),
                   (0.05, 0.10), (0.05, 0.20), (0.05, 0.25)]:
        r = simulate(mu, sg, 0.04, 30)
        sens.append({"mu_pct": r["mu_pct"], "sigma_pct": r["sigma_pct"],
                     "success_pct": r["success_pct"],
                     "median_final": r["median_final"]})
    payload = {
        "meta": {"model": "lognormal real, retiro al inicio de cada año, "
                          "sin impuestos/comisiones/pensión",
                 "initial": 100, "paths": PATHS, "seed": SEED,
                 "defaults": {"mu_pct": 5, "sigma_pct": 15,
                              "withdrawal_rate_pct": 4, "years": 30}},
        "base": {k: v for k, v in base.items() if k != "fan"},
        "base_fan": base["fan"], "withdrawal_grid": grid, "sensitivity": sens,
    }
    write_js(ROOT / "docs" / "withdrawal-data.js", "WITHDRAWAL_DATA", payload)
    write_json(ROOT / "outputs" / "withdrawal_summary.json", payload)
    print("base 5/15/4%/30a éxito", base["success_pct"], "% mediana final",
          base["median_final"], "p10", base["p10_final"])
    print("rejilla retiro:", grid)
    print("sensibilidad:", sens)


if __name__ == "__main__":
    main()
