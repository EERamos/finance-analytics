# Borrador — Peso/dólar (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: LinkedIn o X (hilo corto).
- Fuente: sección XVIII del sitio, `macro/mxn_decomposition.py`,
  datos yfinance (SPY ajustado, MXN=X), corte 2026-12-11.
  Ejemplo genérico y educativo, sin datos de ninguna cartera.

## Texto propuesto

Si compras un ETF de EE. UU. desde México sin cobertura cambiaria, no
tienes una posición: tienes dos. El activo y el peso.

Desde diciembre de 2003:

• SPY en dólares: +10.50% anual
• Peso frente al dólar: −2.49% anual (11.36 → 20.00 MXN/USD)
• SPY valorado en pesos: +13.25% anual

Y con menos susto: volatilidad 18.2% en pesos vs 18.6% en dólares, y
peor drawdown −36.5% vs −55.2%. ¿La razón? Correlación diaria
activo-divisa de −0.37: cuando la bolsa cae, el peso suele
depreciarse y amortigua.

En la crisis de 2008-09: SPY −36.6% en USD, pero −13.3% en MXN.
En el COVID: −33.7% → −11.8%.

No siempre ayuda: en 2022 el peso se apreció y el golpe fue mayor en
pesos (−18.6% → −22.7%). El colchón cambiario es histórico, no una
garantía.

Descomposición completa año a año: [enlace al sitio, sección XVIII]

Análisis y educación, no asesoramiento de inversión.

## Notas para Eduardo

- Cifras verificadas contra `outputs/mxn_summary.json`.
- Límite declarado en el sitio: spot de cierre Yahoo, no FIX Banxico;
  sin comisiones de conversión ni impuestos.
