#!/usr/bin/env python3
"""XXIII. Tax-loss harvesting: simulador aritmético (MODELO etiquetado).

Sin datos de mercado ni de ninguna persona: capital genérico, una
posición con pérdida latente, ganancia realizada a compensar y tipo
marginal genérico. Aritmética: ahorro hoy = mín(pérdida cosechada,
ganancia + límite contra ingreso ordinario) x tipo; la base de coste
del sustituto baja en la pérdida, así que gran parte es diferimiento,
no regalo: el modelo muestra el coste futuro si el sustituto recupera
y se vende al mismo tipo. NO es asesoramiento fiscal; reglas reales
(wash sale, plazos, país, tipo de ganancia) varían y no se modelan
salvo el aviso. Misma fórmula en JS (validada contra Python).
Uso: .venv/bin/python risk/tax_loss_harvesting.py
"""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import write_js, write_json

ORDINARY_LIMIT = 3000.0   # genérico ilustrativo (USD), editable en la web


def harvest(loss: float, gain: float, rate_pct: float,
            ordinary_limit: float = ORDINARY_LIMIT,
            future_rate_pct: float | None = None) -> dict:
    """loss/gain >= 0. Ahorro hoy y coste futuro si recupera todo."""
    rate = rate_pct / 100
    future = (future_rate_pct if future_rate_pct is not None else rate_pct) / 100
    offset_gain = min(loss, gain)
    offset_ordinary = min(loss - offset_gain, ordinary_limit)
    carried = loss - offset_gain - offset_ordinary
    saving_now = (offset_gain + offset_ordinary) * rate
    # base menor en `loss`: al vender el sustituto tras recuperar,
    # la ganancia extra es `loss` (si se usa el arrastre, compensa)
    future_cost = max(loss - carried, 0.0) * future
    return {"loss": loss, "gain": gain, "rate_pct": rate_pct,
            "offset_gain": round(offset_gain, 2),
            "offset_ordinary": round(offset_ordinary, 2),
            "carried_forward": round(carried, 2),
            "saving_now": round(saving_now, 2),
            "future_cost_if_recovers": round(future_cost, 2),
            "net_if_same_rate": round(saving_now - future_cost, 2)}


def build() -> dict:
    base = harvest(20000, 15000, 20)
    grid = [harvest(loss, gain, rate)
            for loss in (5000, 20000, 50000)
            for gain in (0, 15000, 50000)
            for rate in (15, 20, 30)]
    return {"meta": {"kind": "modelo aritmético etiquetado, sin datos de mercado",
                     "ordinary_limit": ORDINARY_LIMIT,
                     "note": "No es asesoramiento fiscal. Wash sale y reglas "
                             "por país no modeladas: verificar antes de actuar."},
            "base": base, "grid": grid}


def main() -> None:
    payload = build()
    write_js(ROOT / "docs/tlh-data.js", "TLH_DATA", payload)
    write_json(ROOT / "outputs/tlh_summary.json", payload)
    print("base:", payload["base"])


if __name__ == "__main__":
    main()
