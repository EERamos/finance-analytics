# Borrador — TIPS y breakeven de inflación (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XXXI del sitio, `macro/tips_breakeven.py`, FRED
  (DFII10/DGS10/T10YIE/CPIAUCSL) al 2026-12-10 + yfinance TIP/IEF.
  Análisis/educación, no asesoramiento.

## Texto propuesto

El mercado de bonos, en tres números (10 años, FRED, 2026-12-10):

• Nominal: 4.93%
• Real (TIPS): 2.80% — percentil 99 desde 2003
• Breakeven de inflación: 2.13%

Traducción: si la inflación media de la próxima década supera el
2.13%, el TIPS gana al bono nominal; si queda por debajo, pierde.

¿Acertó antes? En 166 meses solapados, la inflación realizada a
10 años fue 2.24% medio contra breakeven de 2.11% una década antes:
error medio +0.13 pp, pero error absoluto medio 0.64 pp y
correlación −0.30. Nivel razonable, timing pobre.

Breakeven ≠ inflación esperada: mezcla expectativa, prima de riesgo
y liquidez. En 2008 cayó a 0.04% por liquidez, no por expectativas.

Y el TIPS cotizado protege del IPC, no del precio: en 2021–2022 TIP
hizo −7.3% (IEF −18.0%) porque el tipo real subió.

Código y datos, reproducibles: [enlace al sitio, sección XXXI]

Análisis y educación, no asesoramiento de inversión. Rentabilidad
pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/tips_summary.json`.
- El breakeven del 2026-12-11 en FRED (2.09%) va un día por delante
  de sus patas nominal/real; se usa la fecha común 2026-12-10.
