#!/usr/bin/env python3
"""DCF de sensibilidad — modelo ILUSTRATIVO, sin empresa real.

No se usan cifras reportadas de ninguna compañía: no hay en el repo una
fuente gratuita verificada de estados financieros con fecha de corte, así
que inventar/raspar un FCF «real» sería justo lo que este sitio evita.
El lector mueve los supuestos (sliders en la web) sobre una empresa
ficticia: FCF inicial = 100 unidades monetarias, crecimiento constante
g durante 10 años, valor terminal de Gordon con gT, descuento WACC.
La misma fórmula corre en Python (aquí, rejilla de referencia) y en JS
(docs/wave3.js); tests/test_wave3.py + tests/validate_wave3.js comprueban
que coinciden. Análisis/educación — no es asesoramiento de inversión.

Uso: python valuation/dcf_sensitivity.py
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULTS = {"fcf0": 100.0, "growth": 0.08, "wacc": 0.10,
            "terminal_growth": 0.025, "years": 10, "shares": 100.0,
            "net_debt": 0.0}


def dcf(fcf0: float, growth: float, wacc: float, terminal_growth: float,
        years: int = 10, shares: float = 100.0, net_debt: float = 0.0) -> dict:
    """Valor empresa = PV(FCF 1..N) + PV(valor terminal de Gordon)."""
    if wacc <= terminal_growth:
        raise ValueError("WACC debe superar el crecimiento terminal")
    if fcf0 <= 0 or shares <= 0 or years < 1:
        raise ValueError("FCF, acciones y años deben ser positivos")
    fcfs = [fcf0 * (1 + growth) ** t for t in range(1, years + 1)]
    pv_fcfs = [f / (1 + wacc) ** t for t, f in enumerate(fcfs, 1)]
    tv = fcfs[-1] * (1 + terminal_growth) / (wacc - terminal_growth)
    pv_tv = tv / (1 + wacc) ** years
    ev = sum(pv_fcfs) + pv_tv
    return {"enterprise_value": ev, "pv_explicit": sum(pv_fcfs),
            "pv_terminal": pv_tv, "terminal_value_undiscounted": tv,
            "tv_share_pct": 100 * pv_tv / ev,
            "equity_value": ev - net_debt,
            "value_per_share": (ev - net_debt) / shares,
            "fcfs": fcfs, "pv_fcfs": pv_fcfs}


def main() -> int:
    d = DEFAULTS
    base = dcf(d["fcf0"], d["growth"], d["wacc"], d["terminal_growth"],
               d["years"], d["shares"], d["net_debt"])
    waccs = [round(0.07 + 0.005 * i, 4) for i in range(13)]       # 7%..13%
    gts = [round(0.005 * i, 4) for i in range(9)]                  # 0%..4%
    grid = [[round(dcf(d["fcf0"], d["growth"], w, gt, d["years"],
                        d["shares"], d["net_debt"])["value_per_share"], 4)
             for gt in gts] for w in waccs]
    growths = [round(0.02 * i, 4) for i in range(9)]               # 0%..16%
    grid_g = [[round(dcf(d["fcf0"], g, w, d["terminal_growth"], d["years"],
                          d["shares"], d["net_debt"])["value_per_share"], 4)
               for g in growths] for w in waccs]

    def shock(**kw):
        p = {**d, **kw}
        v = dcf(p["fcf0"], p["growth"], p["wacc"], p["terminal_growth"],
                p["years"], p["shares"], p["net_debt"])["value_per_share"]
        return round(v, 4), round(100 * (v / base["value_per_share"] - 1), 2)

    payload = {
        "meta": {"kind": "modelo ilustrativo (empresa ficticia, sin datos reales)",
                 "generated_by": "valuation/dcf_sensitivity.py",
                 "formula": "EV = sum FCF_t/(1+WACC)^t + [FCF_N(1+gT)/(WACC-gT)]/(1+WACC)^N"},
        "defaults": d,
        "base": {k: (round(v, 4) if isinstance(v, float) else
                     [round(x, 4) for x in v]) for k, v in base.items()},
        "grid_wacc_x_terminal": {"waccs": waccs, "terminal_growths": gts,
                                 "value_per_share": grid},
        "grid_wacc_x_growth": {"waccs": waccs, "growths": growths,
                               "value_per_share": grid_g},
        "shocks": {  # sensibilidad local: qué mueve la aguja
            "wacc_menos_1pp": shock(wacc=d["wacc"] - 0.01),
            "wacc_mas_1pp": shock(wacc=d["wacc"] + 0.01),
            "growth_mas_2pp": shock(growth=d["growth"] + 0.02),
            "growth_menos_2pp": shock(growth=d["growth"] - 0.02),
            "terminal_mas_1pp": shock(terminal_growth=d["terminal_growth"] + 0.01),
            "terminal_menos_1pp": shock(terminal_growth=d["terminal_growth"] - 0.01),
        },
    }
    (ROOT / "docs" / "dcf-data.js").write_text(
        "window.DCF_DATA = " + json.dumps(payload) + ";\n", encoding="utf-8")
    (ROOT / "outputs" / "dcf_summary.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"base": payload["base"], "shocks": payload["shocks"]},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
