# Borrador — Prima por plazo y prima de riesgo (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XLV–XLVI del sitio,
  `macro/term_premium_curve.py`, `valuation/equity_risk_premium.py`,
  FRED T10Y2Y/T10Y3M/THREEFYTP10/DGS10/DFII10 al 2026-12-04/10/11,
  Shiller (CAPE hasta 2023-09) y distribuciones SPY yfinance al
  2026-12-11. Análisis/educación, no asesoramiento.

## Texto propuesto

El 10 años de EE. UU. al 5.01% (2026-12-04) se descompone en
4.11% de expectativas de tipos + 0.90% de prima por plazo (modelo
ACM de la Fed de NY). La prima fue negativa el 13% de los días
desde 1961: a veces el mercado paga por prestar a largo.

La curva ya no está invertida (10a−2a +0.14 pp, 10a−3m +0.51 pp
al 2026-12-11), tras la inversión más larga del 10a−3m: 30 meses
invertido entre 2022-11 y 2025-08, sin recesión NBER en los 24
meses tras el inicio. Antes: 5 de 6 episodios con recesión,
adelanto mediano de 10 meses (rango 1–17). Termómetro con rezago
variable, no reloj.

Prima de riesgo: SPY distribuye 1.07% y el bono a 10 años rinde
4.93%. Por Gordon (D/P + g), la bolsa iguala al bono si el
crecimiento nominal por acción es 3.86% anual perpetuo; para una
prima de 3 pp haría falta 6.86%. Quien elige g, elige la prima.

El CAPE de Shiller se detuvo en 30.8 (2023-09, percentil 95); no
hay CAPE actual verificado en el repo y no se inventa. Con
1/CAPE en el quintil caro, el retorno real a 10 años histórico
fue +4.2% anual mediano; en el barato, +10.6%.

Código y datos, reproducibles: [enlace al sitio, secciones
XLV–XLVI]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/termpremium_summary.json` y
  `outputs/erp_summary.json`.
- Prima por plazo = estimación de modelo ACM, no observable;
  Gordon sin buyback yield (sin fuente gratuita verificada).
