# Audit — market refresh 2026-12-13 (Front 4)
- Refreshed: yfinance via tools/refresh_markets.py (last close 2026-12-11,
  Friday; Sunday refresh adds no equity session), strategies/sector_rotation.py,
  risk/options_iv.py, macro/mxn_carry.py with FRED refresh. Flagship SOXL
  numbers unchanged (cut-off 2026-12-11, signal: in cash); sector/VIX/MXN
  data files byte-identical apart from cache-source labels, which were reverted.
- New (English): docs/market-refresh.html + docs/market-refresh-data.js,
  built by tools/build_market_refresh.py. Sector rotation 11 SPDR (3m leader
  XLV +7.39%, laggard XLK -15.21%, SPY -7.08%, defensives +4.85% vs cyclicals
  -3.90%); VIX curve 23.29/23.25/24.22/24.89, slope +0.97 (18.6th pctile,
  contango), VIX 84th pctile; MXN carry gap 2.69pp (FRED Oct-2026, lag
  declared) vs 12m spot depreciation +10.34%, spot 19.821 on 2026-12-13
  (Sunday FX print, labelled). Sources/licences on page; not advice.
- Tests: tests/test_market_refresh.py 4/4; node --check data; local HTTP 200.
