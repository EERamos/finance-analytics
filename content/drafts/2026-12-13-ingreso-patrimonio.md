# Borrador — Transferencias en percentil 98 y patrimonio en 811% del ingreso (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXIX–CXX del sitio,
  `macro/personal_income_composition.py`,
  `macro/household_net_worth.py`, FRED serie a serie.
  Análisis/educación, no asesoramiento.

## Texto propuesto

¿De dónde sale el ingreso personal en EE. UU.? Salarios 48,9%,
transferencias 18,9% (percentil 98 desde 1959; pico COVID
33,5%), cuña fiscal 12,2%. Ingreso real +1,3% interanual,
per cápita derivado +1,0%. La cuota de transferencias sube
cuando el salario cae (corr. −0,97 entre cuotas): es el
estabilizador ya actuado, no una señal adelantada.

¿Y el patrimonio? Hogares + sin ánimo de lucro: 196,3 billones
USD, 811% del ingreso disponible (percentil 99, mediana
histórica 541%) y 594% del PIB. Riqueza y consumo coinciden
(corr. 0,58), pero forward el efecto riqueza casi se desvanece
(PCE real 0,12, SPY −0,16). Stock agregado a valor de mercado,
no caja de la familia mediana.

Código y datos, reproducibles: [enlace al sitio, secciones CXIX–CXX]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/personalincome_summary.json`
  y `outputs/networth_summary.json`.
- Ahorro ya en LXXIV y deuda/morosidad en LIV; residuo y real
  per cápita derivados y etiquetados (A067RP1M027SBEA no existe
  con ese id en FRED). Bucket transferencias >20% = 11 meses
  COVID; bucket <10% sin SPY (antes de 1993). Patrimonio Z.1
  NSA sobre flujos SAAR, pasivos derivados.
