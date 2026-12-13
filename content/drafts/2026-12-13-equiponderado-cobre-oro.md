# Borrador — Equiponderado y cobre/oro (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LI–LII del sitio,
  `strategies/equal_weight_concentration.py`,
  `macro/copper_gold_ratio.py`, yfinance/FRED mensual al 2026-11.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Mismo S&P 500, dos pesos: desde 2003 RSP hizo 11.2× y SPY 11.6×,
pero el ratio equiponderado/capitalización está 24% bajo su pico de
2014. Una década top-heavy, y en rodante a 3 años RSP pierde 2.6 pp
anuales.

¿Rebota por venir rezagado? En esta muestra no: la correlación
exceso pasado→forward es 0.06. El cuartil líder siguió ganando más
a menudo que el rezagado. Desconcentrar costó volatilidad y
drawdown, no salió gratis.

Cobre/oro: ratio en percentil 6 desde 2000 (el oro corrió mucho
más), +22% en 12 meses. Coincide con el 10 años (corr. de cambios
0.50), pero forward no predice: 42% de las subidas fuertes fueron
falsas señales.

Código y datos, reproducibles: [enlace al sitio, secciones LI–LII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/equalweight_summary.json` y
  `outputs/coppergold_summary.json`.
- RSP desde 2003-05 (sin dot-com), proxy de concentración con sesgo
  a tamaño medio; cobre/oro son futuros continuos HG=F/GC=F con roll.
