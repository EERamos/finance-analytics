# Borrador — PIB/GDPNow y expectativas Michigan (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXXXIV–LXXXV del sitio,
  `macro/gdp_nowcast_regimes.py`, `macro/michigan_expectations.py`,
  FRED al 2026-07 (PIB), 2026-10 (GDPNow/Michigan) y 2026-11 (IPC).
  Análisis/educación, no asesoramiento.

## Texto propuesto

PIB real +4,3% anualizado en el trimestre de julio (+2,3%
interanual) y GDPNow marca +1,5% para el trimestre en curso. El
nowcast acierta el signo y falla el tamaño: error absoluto medio de
1,4 pp en 61 trimestres contra el realizado revisado (1,3 pp sin el
COVID). Y el régimen de crecimiento llega tarde a la bolsa:
correlación −0,14 con SPY a 4 trimestres.

El hogar espera 4,7% de inflación a un año (percentil 87 desde
1978) con el IPC en 3,7%. La encuesta sesga poco en media (−0,1 pp)
pero extrapola: correlación 0,90 con el IPC del momento contra 0,77
con el realizado a 12 meses. Cuando espera 4–5%, el realizado
mediano fue 3,6%.

Código y datos, reproducibles: [enlace al sitio, secciones LXXXIV–LXXXV]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/gdpnow_summary.json` y
  `outputs/michigan_summary.json`.
- Nowcast contra realizado revisado (no avance BEA); regímenes con
  rezago 1T y forward solapado; Michigan buckets solapados.
