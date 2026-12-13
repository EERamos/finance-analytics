#!/usr/bin/env python3
"""Concentración de cartera (ola 4) — matemática pura sobre pesos.

HHI = suma de pesos^2 (pesos normalizados a 1). Número efectivo de
posiciones = 1/HHI. Entropía normalizada = H / log(n). El sitio deja
al lector mover pesos ilustrativos (etiquetados como tales, sin datos
de ninguna cartera real) y valida su JS contra esta referencia.
Ignora correlaciones: dos posiciones muy correlacionadas concentran
más de lo que dice el HHI — límite declarado en el sitio.

Uso: python risk/concentration.py
"""
from __future__ import annotations
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Preset ilustrativo del sitio (NO es una cartera real)
PRESET = [{"name": "Posición A", "weight_pct": 40},
          {"name": "Posición B", "weight_pct": 25},
          {"name": "Posición C", "weight_pct": 15},
          {"name": "Posición D", "weight_pct": 10},
          {"name": "Posición E", "weight_pct": 6},
          {"name": "Posición F", "weight_pct": 4}]


def concentration(weights: list[float]) -> dict:
    """Pesos cualesquiera >=0; se normalizan. Devuelve métricas."""
    total = sum(weights)
    if total <= 0:
        raise ValueError("pesos deben sumar > 0")
    w = sorted((x / total for x in weights), reverse=True)
    n = len([x for x in w if x > 0])
    hhi = sum(x * x for x in w)
    entropy = -sum(x * math.log(x) for x in w if x > 0)
    return {
        "n_positions": n,
        "hhi": hhi,
        "hhi_10000": hhi * 10000,
        "effective_n": 1.0 / hhi if hhi else 0.0,
        "top1_pct": 100 * w[0],
        "top3_pct": 100 * sum(w[:3]),
        "entropy_norm": entropy / math.log(n) if n > 1 else 0.0,
        "equal_weight_hhi": 1.0 / n if n else 0.0,
        # golpe a la cartera si la mayor posición cae 30% y el resto no se mueve
        "shock_top1_minus30_pct": -30 * w[0],
        "shock_all_minus20_pct": -20.0,
    }


def main() -> int:
    preset_w = [p["weight_pct"] for p in PRESET]
    cases = {
        "preset_ilustrativo": preset_w,
        "equiponderada_6": [1, 1, 1, 1, 1, 1],
        "una_sola": [100],
        "dos_50_50": [50, 50],
        "dominante_90": [90, 4, 3, 2, 1, 0],
    }
    payload = {
        "meta": {"kind": "pesos ilustrativos introducidos por el lector; "
                         "sin datos de cartera real",
                 "generated_by": "risk/concentration.py",
                 "hhi": "suma de pesos normalizados al cuadrado; "
                        "efectivas = 1/HHI"},
        "preset": PRESET,
        "reference": {k: {kk: round(vv, 6) if isinstance(vv, float) else vv
                          for kk, vv in concentration(v).items()}
                      for k, v in cases.items()},
    }
    (ROOT / "docs" / "concentration-data.js").write_text(
        "window.CONCENTRATION_DATA = " + json.dumps(payload) + ";\n",
        encoding="utf-8")
    (ROOT / "outputs" / "concentration_summary.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload["reference"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
