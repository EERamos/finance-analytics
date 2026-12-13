# Finance Analytics

Quant finance analytics by **Eduardo Ramos, CFA** — backtests, risk,
volatility, sector rotation and macro, with reproducible code.

Every analysis shows its data source, assumptions, costs and cut-off date.
Backtests include transaction costs and drawdown, not just returns.

**Sitio interactivo:** https://eeramos.github.io/finance-analytics/
(GitHub Pages desde `main/docs`; sin build, HTML/CSS/JS vanilla.)

## Análisis insignia: SOXL con 3 señales

Backtest honesto de timing semanal sobre SOXL (ETF 3x diario de
semiconductores), 2010-04-16 → 2026-12-11, coste 10 pb/operación,
datos yfinance (precios ajustados), SMH como proxy de semiconductores:

| | Múltiplo | CAGR | Vol | Sharpe | Max DD |
|---|---|---|---|---|---|
| Estrategia 3 señales | 63.12× | 28.26% | 69.9% | 0.71 | −80.5% |
| Buy & hold SOXL | 42.64× | 25.27% | 94.5% | 0.72 | −90.5% |
| Buy & hold SPY | 7.90× | 13.21% | 17.2% | 0.81 | −33.7% |

18 entradas, 38.9% de aciertos, 72.3% del tiempo en mercado. El timing
mejoró el múltiplo pero no el Sharpe, y el drawdown siguió siendo brutal.
El sitio permite variar coste (0–50 pb) y umbral de calma (3–8%) sobre una
rejilla de 25 backtests precalculados, ver todas las operaciones, el decay
del 3x y la rotación sectorial XLP vs XLK (1998–2026).

## Ola 2: riesgo (drawdowns, correlaciones, prima de volatilidad)

Secciones VII–IX del sitio, datos yfinance, corte 2026-12-11
(`risk/drawdowns.py`, `risk/correlations.py`, `risk/vol_premium.py`):

- **Drawdown y recuperación:** SPY −55.2% (valle 2009-03-09), 4.9 años
  bajo el agua; su episodio más largo fue el dot-com (2000-03-24 →
  2006-10-26, 6.6 años, −47.5%). XLP «defensivo»: −35.9% peor episodio.
  SOXL: −90.5% (2021-12-27 → 2022-10-14), recuperado 2026-02-25 tras
  4.2 años; desde el valle hacía falta +948% para empatar. Al corte,
  SOXL está −88.8% bajo su máximo de 2026-06-22 (episodio abierto).
  SOXL no cubre 2008 (desde 2010) y XLP no cubre los noventa (desde 1998).
- **Correlaciones en crisis:** TLT cubrió en la GFC (+14.2% con SPY
  −36.6%, corr −0.44) y en el COVID (+14.2% vs SPY −33.7%), pero en
  2022 cayó −29.4% junto a SPY (−18.6%): la cobertura de bonos depende
  del tipo de crisis. XLP no cubre, amortigua (corr 0.92 en el COVID,
  −24.2%). Correlación rodante 63/252 sesiones con crisis sombreadas.
- **Prima de volatilidad:** desde 1993, VIX mediano 17.7 y prima ex
  post (VIX − RV de SPY en las 21 sesiones siguientes) mediana
  +4.4 puntos, positiva 83% de los días; peor lectura −66.5 puntos el
  2020-02-19. El VIX es del S&P 500, no de SOXL: no hay historia
  gratuita de IV de SOXL (yfinance solo da la cadena vigente), así que
  SOXL entra solo con su RV realizada (mediana 73.8% vs 12.5% de SPY).

## Cómo ejecutar

```bash
python3 -m venv .venv
.venv/bin/pip install pandas numpy matplotlib yfinance
.venv/bin/python strategies/soxl_timing.py --refresh   # regenera docs/soxl-data.js
.venv/bin/python strategies/sector_rotation.py          # regenera docs/sector-data.js
.venv/bin/python risk/drawdowns.py --refresh            # ola 2: docs/drawdown-data.js
.venv/bin/python risk/correlations.py                   # ola 2: docs/correlation-data.js
.venv/bin/python risk/vol_premium.py                    # ola 2: docs/vol-data.js
.venv/bin/python tests/test_soxl_timing.py              # tests ola 1
.venv/bin/python tests/test_risk_wave2.py               # tests ola 2
node tests/validate_wave2.js                            # validación web sin navegador
# sitio: abrir docs/index.html o servir docs/ con cualquier servidor estático
```

Ver `AUDIT.md` para comandos exactos, fuente, corte y límites conocidos.

| Folder | Focus |
|---|---|
| `strategies/` | Systematic strategies and honest backtests |
| `risk/` | Volatility, drawdown, VaR, options |
| `macro/` | Inflation, rates, Banxico / Fed |
| `docs/` | Interactive site (GitHub Pages) |
| `tests/` | Signal-logic + sanity tests |

Specialist analyst definitions live in `agents/`, including an editor/QA
agent that verifies every figure before publication. Nothing is published
without human approval.

**Disclaimer:** analysis and education only — not investment advice.
SOXL is a 3x daily leveraged ETF; leveraged-ETF decay applies.
