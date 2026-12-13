#!/usr/bin/env python3
"""Griegas Black-Scholes (ola 4) — matemática pura, modelo etiquetado.

Sin datos de mercado: precios teóricos de opciones europeas sin
dividendos bajo Black-Scholes (volatilidad constante, sin fricciones).
Genera la referencia numérica contra la que se valida el JS del sitio
(tests/validate_wave4.js) y los valores por defecto de la sección XIV.
Theta por día natural; vega por punto de volatilidad (1 pp); rho por
punto de tasa (1 pp). Análisis/educación, no asesoramiento.

Uso: python risk/options_greeks.py
"""
from __future__ import annotations
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULTS = {"spot": 100.0, "strike": 100.0, "days": 90,
            "vol_pct": 30.0, "rate_pct": 4.0}


def _ncdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _npdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def black_scholes(spot: float, strike: float, years: float,
                  vol: float, rate: float, kind: str = "call") -> dict:
    """Precio y griegas de una opción europea sin dividendos.

    theta: por día natural. vega: por +1 pp de vol. rho: por +1 pp de tasa.
    En el límite T->0 devuelve el payoff intrínseco y delta escalón."""
    if years <= 0 or vol <= 0:
        intrinsic = max(spot - strike, 0.0) if kind == "call" \
            else max(strike - spot, 0.0)
        delta = (1.0 if spot > strike else 0.0) if kind == "call" \
            else (-1.0 if spot < strike else 0.0)
        return {"price": intrinsic, "delta": delta, "gamma": 0.0,
                "theta_per_day": 0.0, "vega_per_pp": 0.0, "rho_per_pp": 0.0}
    sq = vol * math.sqrt(years)
    d1 = (math.log(spot / strike) + (rate + 0.5 * vol ** 2) * years) / sq
    d2 = d1 - sq
    disc = math.exp(-rate * years)
    if kind == "call":
        price = spot * _ncdf(d1) - strike * disc * _ncdf(d2)
        delta = _ncdf(d1)
        theta = (-spot * _npdf(d1) * vol / (2 * math.sqrt(years))
                 - rate * strike * disc * _ncdf(d2)) / 365.0
        rho = strike * years * disc * _ncdf(d2) / 100.0
    else:
        price = strike * disc * _ncdf(-d2) - spot * _ncdf(-d1)
        delta = _ncdf(d1) - 1.0
        theta = (-spot * _npdf(d1) * vol / (2 * math.sqrt(years))
                 + rate * strike * disc * _ncdf(-d2)) / 365.0
        rho = -strike * years * disc * _ncdf(-d2) / 100.0
    gamma = _npdf(d1) / (spot * sq)
    vega = spot * _npdf(d1) * math.sqrt(years) / 100.0
    return {"price": price, "delta": delta, "gamma": gamma,
            "theta_per_day": theta, "vega_per_pp": vega, "rho_per_pp": rho}


def main() -> int:
    d = DEFAULTS
    years = d["days"] / 365.0
    ref = {}
    for kind in ("call", "put"):
        ref[kind] = {k: round(v, 6) for k, v in black_scholes(
            d["spot"], d["strike"], years, d["vol_pct"] / 100,
            d["rate_pct"] / 100, kind).items()}
    # escenarios de referencia: spot 80/100/120, vol 15/30/60, días 7/90/365
    scenarios = []
    for spot in (80.0, 100.0, 120.0):
        for vol_pct in (15.0, 30.0, 60.0):
            for days in (7, 90, 365):
                row = {"spot": spot, "vol_pct": vol_pct, "days": days}
                for kind in ("call", "put"):
                    row[kind] = {k: round(v, 6) for k, v in black_scholes(
                        spot, 100.0, days / 365.0, vol_pct / 100, 0.04,
                        kind).items()}
                scenarios.append(row)
    payload = {
        "meta": {"kind": "modelo Black-Scholes europeo sin dividendos; "
                         "sin datos de mercado",
                 "generated_by": "risk/options_greeks.py",
                 "theta": "por día natural", "vega": "por +1 pp de vol",
                 "rho": "por +1 pp de tasa"},
        "defaults": d, "reference_at_defaults": ref, "scenarios": scenarios,
    }
    (ROOT / "docs" / "greeks-data.js").write_text(
        "window.GREEKS_DATA = " + json.dumps(payload) + ";\n", encoding="utf-8")
    (ROOT / "outputs" / "greeks_summary.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(ref, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
