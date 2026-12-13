# Borrador — XLF/XLK ante tipos y cuota de letras (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXXXVI–LXXXVII del sitio,
  `strategies/xlf_xlk_rates.py`, `macro/treasury_bill_share.py`,
  FRED/yfinance al 2026-11 (ETF/tipos) y 2026-07 (Z.1).
  Análisis/educación, no asesoramiento.

## Texto propuesto

¿Bancos ganan cuando sube el tipo a 10 años? La beta completa
XLF−XLK es +1,3% por punto de subida mensual, pero la rodante de 36
meses es −1,9% y la correlación total 0,04: la beta se rompe por
era (de −3,8 en 1999–2007 a +11,8 en 2020–2022). Desde 1998 XLF
rindió 5,1× contra 13,4× de XLK.

El Tesoro se financia corto: 7,1 billones USD en letras, el 22,5%
de la deuda negociable (percentil 33 desde 1945; mínimo 10,6% en
2015, máximo 45,8% en 1975). En la escalera SHY/IEF/TLT desde 2002,
TLT y IEF empatan en CAGR (3,4%) con el doble de volatilidad en TLT.

Código y datos, reproducibles: [enlace al sitio, secciones LXXXVI–LXXXVII]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/sectorrates_summary.json` y
  `outputs/billshare_summary.json`.
- Beta descriptiva sin beneficios sectoriales; cuota Z.1 trimestral
  con rezago; carry/precio proxy; sin serie de buyback verificada.
