# Borrador — Carry del peso y coste de la cola (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LVI–LVII del sitio, `macro/mxn_carry.py`,
  `risk/vol_of_vol_skew.py`, FRED al 2026-10 (diferencial) y
  yfinance al 2026-12-11 (VVIX/SKEW). Análisis/educación, no
  asesoramiento.

## Texto propuesto

El carry del peso paga cada vez menos: diferencial a 3 meses de
2.69 pp (percentil 5 desde 1997; mediana 5.6 pp). Desde 1997 el
carry sin apalancar hizo 3.12× (CAGR 3.9%), pero con drawdown de
−33% y peor mes de −16.8% (marzo 2020).

Y no diversifica: correlación 0.57 con SPY; en el peor decil de
meses de la bolsa el carry mediano fue −3.4% en el mes.

La cola, cara: VVIX 106 (percentil 80) y SKEW 141 (percentil 90).
Pero nivel alto no anticipó caídas: correlación con SPY forward
6m de 0.16 y 0.05. Seguro caro ≠ crash próximo.

Código y datos, reproducibles: [enlace al sitio, secciones LVI–LVII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/mxncarry_summary.json` y
  `outputs/tailhedge_summary.json`.
- Interbancario OCDE, no TIIE/Cetes tradable; sin costes ni
  impuestos; VVIX/SKEW son índices, no precios de puts.
