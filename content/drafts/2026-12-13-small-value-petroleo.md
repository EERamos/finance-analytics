# Borrador — Small-cap/value y shock petrolero (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XLVII–XLVIII del sitio,
  `strategies/small_value_live.py`, `macro/oil_shock.py`,
  yfinance SPY/IWM/IWD/IWF/XLE mensual al 2026-11 y FRED
  DCOILWTICO al 2026-12-08. Análisis/educación, no asesoramiento.

## Texto propuesto

Desde 2000, IWM hizo 8.1× y SPY 8.2×: casi empate. Pero el ratio
IWM/SPY está 45% bajo su pico de 2011 e IWD/IWF 52% bajo el de
2006. Todo el exceso small/value se ganó en los 2000 (+4.9 y
+6.6 pp anuales de CAGR) y se devolvió en 2010–2026.

Perder contra el índice durante 15 años también es un drawdown,
aunque la cuenta suba: el drawdown relativo máximo de IWD/IWF es
−65%. En rodante a 3 años IWM bate a SPY solo el 40% de las
ventanas; hoy va −1.9 pp anual, mientras value respira
(+3.5 pp).

Petróleo: WTI a $84.21 (percentil 84). En los 22 meses con spike
del WTI (>15% mensual) SPY subió una mediana de +3.0% el mismo
mes y +15.7% a 12 meses: el spike suele venir con demanda, no
solo con shock de oferta.

XLE sí cubre el mes del spike (+10.4% mediano, +6.7 pp sobre
SPY), pero en el peor decil de meses de SPY cayó −9.6% mediano.
Cubre el petróleo, no la bolsa.

Código y datos, reproducibles: [enlace al sitio, secciones
XLVII–XLVIII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/smallvalue_summary.json` y
  `outputs/oil_summary.json`.
- Mensual fin de mes, mes parcial excluido; WTI spot sin roll de
  futuros; XLE es renta variable, no petróleo.
