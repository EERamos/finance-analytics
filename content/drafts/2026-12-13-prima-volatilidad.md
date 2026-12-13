# Borrador — Prima de volatilidad (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XXXVIII del sitio, `risk/vol_premium_deep.py`,
  yfinance ^VIX/SPY/SVXY/UVXY al 2026-12-11.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Vender volatilidad cobra casi siempre: desde 1993 la prima ex
post a 21 sesiones (VIX − volatilidad realizada futura de SPY)
fue positiva el 83.0% de los días, mediana +4.38 puntos.

Y paga de golpe: la peor lectura fue −66.5 puntos el
2020-02-19, con el VIX en 14.4 y la pandemia encima.

El producto que cobra la prima lo resume: SVXY hizo 4.9×
desde 2011 subiendo el 58.6% de los días… con drawdown de
−95.2% y un día de −83.0% en febrero de 2018 (Yahoo).

UVXY, el otro lado, convirtió 1 en prácticamente 0
(CAGR −79%). La prima la paga el decay de futuros.

Frecuencia no es seguridad. Código y datos, reproducibles:
[enlace al sitio, sección XXXVIII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/vrp_summary.json`.
- SVXY era −1x hasta feb-2018 y −0.5x desde entonces; UVXY
  2x→1.5x. Declarado en el sitio.
