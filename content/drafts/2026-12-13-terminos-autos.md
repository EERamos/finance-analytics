# Borrador — Términos de intercambio en máximo y autos sin sentimiento (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CIV–CV del sitio,
  `macro/terms_of_trade.py`, `macro/auto_sales.py`,
  FRED serie a serie. Análisis/educación, no asesoramiento.

## Texto propuesto

¿Ingreso real externo en máximo? Los términos de intercambio
(precios de exportación/importación) están en 112,4, percentil
99,8: exportación +11,8% interanual contra importación +8,1%
(sep-2026). Y aun así la balanza 12m es −922 mil M USD: el
precio ayuda, el volumen manda. Históricamente el deterioro de
términos (<−3%) precedió recesión en 12 meses el 34% de las
veces; la mejora fuerte, solo 18%.

¿Y el consumidor duradero? Autos a 16,3 M SAAR (media 3m,
percentil 64) con producción de vehículos +7,0% interanual,
pero sentimiento Michigan en 48, percentil 0,3. Ventas y
sentimiento coinciden (corr. 0,46); forward con SPY, −0,23:
el nivel caliente (>17 M) rindió +9,4% mediano a 12 meses
contra +18,3% el flojo. Coincide con el ciclo, no lo anuncia.

Código y datos, reproducibles: [enlace al sitio, secciones CIV–CV]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/termstrade_summary.json` y
  `outputs/autosales_summary.json`.
- IR ya fue pass-through en la sección LX (pivote al cociente);
  oct-2025 sin dato en IQ/IR, interanual a 2026-09 declarado.
  EIUIQ/IRFUEL/MVPT no existen con ese id en FRED: no se fingió
  ninguno.
