"use strict";
/* Finance Analytics ola 17 — crédito al consumo (LXIX), beneficios
   corporativos y cuota de beneficio (LXX), deuda emergente EMB vs
   EMLC (LXXI) y bitcoin: vol/correlación/recuperación (LXXII).
   Datos reales FRED/yfinance; escenarios = consulta de tabla o
   aritmética etiquetada. Validado en tests/validate_wave17.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const CC = window.CONSUMERCREDIT_DATA, CP = window.CORPPROFITS_DATA,
        EM = window.EMDEBT_DATA, CV = window.CRYPTOVOL_DATA;
  if (!CC || !CP || !EM || !CV) {
    $("ccr-intro").textContent = "No se pudieron cargar los datos de la ola 17. " +
      "Ejecuta macro/consumer_credit.py, macro/corporate_profits.py, " +
      "macro/em_debt_currency.py y risk/crypto_vol_regimes.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
  const cls = x => x < 0 ? "neg" : "pos";
  const numbers = (id, rows) => {
    $(id).innerHTML = rows.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c || ""}">${v}</dd></div>`).join("");
  };
  const nearest = (grid, key, value) => grid.reduce((best, g) =>
    Math.abs(g[key] - value) < Math.abs(best[key] - value) ? g : best);

  /* tira de edición LXIX–LXXII */
  $("strip-consumercredit").textContent =
    `revolving ${signed(CC.current.rev_yoy_pct, 1)}% i.a. · morosidad tarjetas ${fmt(CC.current.card_delinq_pct, 1)}%`;
  $("strip-corpprofits").textContent =
    `cuota de beneficio ${fmt(CP.current.share_pct, 1)}% del GDI (máximo histórico)`;
  $("strip-emdebt").textContent =
    `EMB CAGR ${fmt(EM.current.emb.cagr_pct, 1)}% vs EMLC ${fmt(EM.current.emlc.cagr_pct, 1)}%`;
  $("strip-cryptovol").textContent =
    `BTC vol 90s ${fmt(CV.current.vol90_pct, 0)}% · corr. QQQ ${fmt(CV.current.corr90, 2)}`;

  /* ================= LXIX. Crédito al consumo ================= */
  const cc = CC.current;
  $("ccr-intro").innerHTML =
    `El crédito al consumo suma <strong>${fmt(cc.total_trn, 1)} billones USD</strong> al ` +
    `${cc.asof.slice(0, 7)}: revolving (tarjetas) ${fmt(cc.rev_trn, 1)} billones ` +
    `(${fmt(cc.rev_share_pct, 0)}%, <strong>${signed(cc.rev_yoy_pct, 1)}% interanual</strong>, ` +
    `percentil ${fmt(cc.rev_yoy_percentile_1990, 0)} desde 1990) y no revolving ` +
    `${fmt(cc.non_trn, 1)} billones (${signed(cc.non_yoy_pct, 1)}% i.a.). Escalado por ` +
    `ingreso disponible es ${fmt(cc.credit_to_dspi_pct, 0)}%, bajo el máximo de ` +
    `${fmt(cc.ratio_max_pct, 0)}% de ${cc.ratio_max_date.slice(0, 4)} y el ` +
    `${fmt(cc.ratio_2019_pct, 0)}% de 2019: el nivel asusta, el ratio no tanto. ` +
    `Dentro del no revolving, al último dato de los proxies ` +
    `(${cc.proxy_asof.slice(0, 7)}, FRED no los actualiza desde 2024) el estudiantil era ` +
    `${fmt(cc.student_trn, 1)} billones (${fmt(cc.student_share_nonrev_pct, 0)}%) y el de ` +
    `vehículo ${fmt(cc.auto_trn, 1)} (${fmt(cc.auto_share_nonrev_pct, 0)}%). La morosidad ` +
    `de tarjetas es ${fmt(cc.card_delinq_pct, 1)}% de saldos (máximo ` +
    `${fmt(cc.card_delinq_max_pct, 1)}% en ${cc.card_delinq_max_date.slice(0, 4)}).`;
  numbers("ccr-numbers", [
    ["Crédito total", fmt(cc.total_trn, 1) + " billones USD", ""],
    ["Revolving i.a.", signed(cc.rev_yoy_pct, 1) + "%", cls(cc.rev_yoy_pct)],
    ["Crédito / ingreso disp.", fmt(cc.credit_to_dspi_pct, 1) + "%", ""],
    ["Morosidad tarjetas", fmt(cc.card_delinq_pct, 1) + "%", ""],
  ]);
  function consumerCreditRow(revYoy) {
    return nearest(CC.scenario_grid, "rev_yoy_pct", revYoy);
  }
  function renderCcScenario() {
    const r = consumerCreditRow(Number($("ccr-scenario").value));
    $("ccr-scenario-out").textContent = signed(r.rev_yoy_pct, 1) + "% i.a.";
    $("ccr-readout").textContent =
      `Revolving creciendo ${signed(r.rev_yoy_pct, 1)}% interanual = bucket «${r.bucket}» ` +
      `(${fmt(r.quarters, 0)} trimestres desde 1987): la morosidad de tarjetas mediana ` +
      `4 trimestres después fue ${fmt(r.card_fwd4q_median_pct, 1)}%, un cambio mediano de ` +
      `${signed(r.card_change_fwd4q_median_pp, 1)} pp (solapado). El crecimiento rápido ` +
      `precede a la morosidad con rezago largo, no la predice mes a mes: mira la ` +
      `correlación por rezagos en los hechos. Consulta histórica, no previsión.`;
    return r.card_change_fwd4q_median_pp;
  }
  $("ccr-scenario").addEventListener("input", renderCcScenario);
  $("ccr-controls").addEventListener("submit", e => e.preventDefault());
  renderCcScenario();
  $("ccr-note").textContent = `1990 → ${cc.asof.slice(0, 7)} · mensual, crecimiento interanual %`;
  const ccChart = makeChart($("ccr-chart"), $("ccr-tip"), $("ccr-chart-readout"), () => {
    const series = [];
    if ($("ccr-show-rev").checked) series.push({ label: "Revolving i.a.", color: "#8c2f1b",
      width: 2.2, data: CC.series.rev_yoy, fmt: v => signed(v, 1) + "%" });
    if ($("ccr-show-non").checked) series.push({ label: "No revolving i.a.", color: "#14532d",
      width: 1.8, dash: [5, 4], data: CC.series.non_yoy,
      fmt: v => signed(v, 1) + "%" });
    return { dates: CC.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["ccr-show-rev", "ccr-show-non"].forEach(id =>
    $(id).addEventListener("change", () => ccChart.draw()));
  ccChart.draw();
  $("ccr-era-table").querySelector("tbody").innerHTML =
    CC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${signed(e.rev_yoy_mean_pct, 1)}%</td>` +
      `<td>${signed(e.non_yoy_mean_pct, 1)}%</td>` +
      `<td>${fmt(e.ratio_end_pct, 1)}%</td>` +
      `<td>${fmt(e.card_delinq_mean_pct, 1)}%</td></tr>`).join("");
  $("ccr-bucket-table").querySelector("tbody").innerHTML =
    CC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${fmt(b.card_delinq_median_pct, 1)}%</td>` +
      `<td>${fmt(b.card_fwd4q_median_pct, 1)}%</td>` +
      `<td class="${cls(b.card_change_fwd4q_median_pp)}">${signed(b.card_change_fwd4q_median_pp, 1)} pp</td></tr>`).join("");
  $("ccr-facts").textContent =
    `Enlace crecimiento→morosidad: corr. revolving i.a. con morosidad de tarjetas ` +
    `${fmt(cc.corr_rev_card_same, 2)} contemporánea y máxima ${fmt(cc.best_lag_corr, 2)} a ` +
    `${fmt(cc.best_lag_quarters, 0)} trimestres de rezago (${fmt(cc.common_quarters, 0)} ` +
    `trimestres): el crédito fácil de hoy es la morosidad de dentro de dos años, con ` +
    `mucho ruido de ciclo en medio. El no revolving, en cambio, correlaciona ` +
    `${fmt(cc.corr_nonrev_all_same, 2)} con la morosidad total contemporánea (crece ` +
    `cuando la morosidad baja). Morosidad total ${fmt(cc.all_delinq_pct, 1)}% contra ` +
    `máximo ${fmt(cc.all_delinq_max_pct, 1)}% en ${cc.all_delinq_max_date.slice(0, 4)} ` +
    `(hipotecas, sección LIV). REVOLSL salta ×2,1 en 1977 por redefinición: por eso ` +
    `el crecimiento se mide desde 1990. Código: macro/consumer_credit.py.`;

  /* ================= LXX. Beneficios corporativos ================= */
  const cp = CP.current;
  $("cp-intro").innerHTML =
    `El margen macro está en máximo histórico: la cuota de beneficio tras impuestos ` +
    `(CPATAX/GDI) es <strong>${fmt(cp.share_pct, 1)}% del ingreso interno</strong> al ` +
    `${cp.asof.slice(0, 7)}, el valor más alto desde 1947 (mediana ` +
    `${fmt(cp.share_median_pct, 1)}%; en 1970 era ${fmt(cp.share_1970_pct, 1)}%, en 2000 ` +
    `${fmt(cp.share_2000_pct, 1)}% y en 2019 ${fmt(cp.share_2019_pct, 1)}%). Beneficios ` +
    `antes de impuestos ${fmt(cp.cp_trn, 1)} billones USD SAAR, ` +
    `${signed(cp.cp_yoy_pct, 0)}% interanual contra PIB ${signed(cp.gdp_yoy_pct, 0)}%: ` +
    `el pastel crece y la porción corporativa también. No es el margen neto del ` +
    `S&amp;P 500 — es toda la economía corporativa — y CP lleva ajustes IVA/CCAdj que ` +
    `CPATAX no replica, así que su diferencia no es «el impuesto».`;
  numbers("cp-numbers", [
    ["Cuota CPATAX/GDI", fmt(cp.share_pct, 1) + "%", ""],
    ["Mediana desde 1947", fmt(cp.share_median_pct, 1) + "%", ""],
    ["Beneficios CP i.a.", signed(cp.cp_yoy_pct, 0) + "%", cls(cp.cp_yoy_pct)],
    ["PIB nominal i.a.", signed(cp.gdp_yoy_pct, 0) + "%", ""],
  ]);
  function corpProfitsRow(sharePct) {
    return nearest(CP.scenario_grid, "share_pct", sharePct);
  }
  function renderCpScenario() {
    const r = corpProfitsRow(Number($("cp-scenario").value));
    $("cp-scenario-out").textContent = fmt(r.share_pct, 0) + "% del GDI";
    $("cp-readout").textContent =
      `Cuota de beneficio de ${fmt(r.share_pct, 0)}% = bucket «${r.bucket}» ` +
      `(${fmt(r.quarters, 0)} trimestres desde 1947): el cambio mediano de la cuota ` +
      `12 trimestres después fue ${signed(r.share_change_fwd12q_median_pp, 1)} pp y SPY ` +
      `rindió mediano ${signed(r.spy_fwd4q_median_pct, 0)}% en los 4 trimestres ` +
      `siguientes a conocerse el dato (solapado, era SPY). Cuota alta no ha sido ` +
      `sinónimo de bolsa mala: la reversión del margen es lenta y parcial. ` +
      `Consulta histórica, no previsión.`;
    return r.share_change_fwd12q_median_pp;
  }
  $("cp-scenario").addEventListener("input", renderCpScenario);
  $("cp-controls").addEventListener("submit", e => e.preventDefault());
  renderCpScenario();
  $("cp-note").textContent = `1947 → ${cp.asof.slice(0, 7)} · trimestral, % del ingreso`;
  const cpChart = makeChart($("cp-chart"), $("cp-tip"), $("cp-chart-readout"), () => {
    const series = [];
    if ($("cp-show-share").checked) series.push({ label: "CPATAX/GDI", color: "#14532d",
      width: 2.2, data: CP.series.share, fmt: v => fmt(v, 1) + "%" });
    if ($("cp-show-pre").checked) series.push({ label: "CP/PIB", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: CP.series.share_pre,
      fmt: v => fmt(v, 1) + "%" });
    return { dates: CP.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["cp-show-share", "cp-show-pre"].forEach(id =>
    $(id).addEventListener("change", () => cpChart.draw()));
  cpChart.draw();
  $("cp-era-table").querySelector("tbody").innerHTML =
    CP.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.share_mean_pct, 1)}%</td>` +
      `<td>${fmt(e.share_max_pct, 1)}%</td>` +
      `<td>${fmt(e.share_end_pct, 1)}%</td></tr>`).join("");
  $("cp-bucket-table").querySelector("tbody").innerHTML =
    CP.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.share_change_fwd12q_median_pp)}">${signed(b.share_change_fwd12q_median_pp, 1)} pp</td>` +
      `<td class="${cls(b.spy_fwd4q_median_pct)}">${signed(b.spy_fwd4q_median_pct, 0)}%</td>` +
      `<td>${fmt(b.spy_fwd4q_pct_positive, 0)}%</td></tr>`).join("");
  $("cp-facts").textContent =
    `Forward honesto: corr. cuota con SPY +4 trimestres ${fmt(cp.corr_share_spy_fwd4, 2)} ` +
    `y +12 trimestres ${fmt(cp.corr_share_spy_fwd12, 2)} (${fmt(cp.spy_quarters, 0)} ` +
    `trimestres era SPY, cuota rezagada 1T): el margen alto no adelanta bolsa mala; ` +
    `el bucket <6% es casi solo crisis (SPY mediano negativo porque la cuota se ` +
    `hundió con la bolsa, no antes). La reversión existe pero es débil: corr. cuota ` +
    `con su cambio +12T ${fmt(cp.corr_share_change_fwd12, 2)}. Cuota antes de ` +
    `impuestos sobre PIB ${fmt(cp.share_pre_gdp_pct, 1)}%, también máximo. ` +
    `Código: macro/corporate_profits.py.`;

  /* ================= LXXI. Deuda emergente EMB vs EMLC ================= */
  const em = EM.current;
  $("em-intro").innerHTML =
    `Mismo emisor, distinta divisa, otro activo: desde ${em.start.slice(0, 4)} EMB ` +
    `(deuda emergente en dólares) rindió <strong>CAGR ${fmt(em.emb.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(em.emb.vol_pct, 0)}%, y EMLC (moneda local) ` +
    `<strong>${fmt(em.emlc.cagr_pct, 1)}%</strong> con vol ${fmt(em.emlc.vol_pct, 0)}% — ` +
    `${fmt(Math.abs(em.emlc_minus_emb_cagr_pp), 1)} pp al año menos asumiendo más ` +
    `riesgo. La diferencia es el dólar: beta mensual a UUP de ` +
    `${fmt(em.emlc.beta_uup, 1)} en EMLC (corr. ${fmt(em.emlc.corr_uup, 2)}) contra ` +
    `${fmt(em.emb.beta_uup, 1)} en EMB (corr. ${fmt(em.emb.corr_uup, 2)}). El cupón ` +
    `local más alto lo pagó la depreciación; sin yield fiable en la descarga, ` +
    `aquí solo hay retorno total realizado.`;
  numbers("em-numbers", [
    ["EMB CAGR", fmt(em.emb.cagr_pct, 1) + "%", cls(em.emb.cagr_pct)],
    ["EMLC CAGR", fmt(em.emlc.cagr_pct, 1) + "%", cls(em.emlc.cagr_pct)],
    ["Beta EMLC al dólar", fmt(em.emlc.beta_uup, 2), "neg"],
    ["Beta EMB al dólar", fmt(em.emb.beta_uup, 2), "neg"],
  ]);
  function emDebtRow(dollarMove) {
    return nearest(EM.scenario_grid, "dollar_move_pct", dollarMove);
  }
  function renderEmScenario() {
    const r = emDebtRow(Number($("em-scenario").value));
    $("em-scenario-out").textContent = signed(r.dollar_move_pct, 0) + "% dólar";
    $("em-readout").textContent =
      `Si el dólar (UUP) se moviera ${signed(r.dollar_move_pct, 0)}% en el periodo, la ` +
      `beta histórica implicaría EMB ${signed(r.emb_implied_pct, 1)}%, EMLC ` +
      `${signed(r.emlc_implied_pct, 1)}% y AGG ${signed(r.agg_implied_pct, 1)}% por el ` +
      `canal divisa (aritmética beta × movimiento, sin cupón, alfa ni spreads). ` +
      `En meses con dólar >+2% EMLC rindió mediano ` +
      `${signed(EM.buckets[3].emlc_median_pct, 1)}% y solo fue positivo el ` +
      `${fmt(EM.buckets[3].emlc_pct_positive, 0)}% de las veces. No es una previsión ` +
      `del dólar.`;
    return r.emlc_implied_pct;
  }
  $("em-scenario").addEventListener("input", renderEmScenario);
  $("em-controls").addEventListener("submit", e => e.preventDefault());
  renderEmScenario();
  $("em-note").textContent = `${em.start.slice(0, 4)} → ${em.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const emChart = makeChart($("em-chart"), $("em-tip"), $("em-chart-readout"), () => {
    const series = [];
    if ($("em-show-emb").checked) series.push({ label: "EMB (USD)", color: "#14532d",
      width: 2.2, data: EM.series.emb, fmt: v => fmt(v, 2) + "×" });
    if ($("em-show-emlc").checked) series.push({ label: "EMLC (local)", color: "#8c2f1b",
      width: 2.0, data: EM.series.emlc, fmt: v => fmt(v, 2) + "×" });
    if ($("em-show-agg").checked) series.push({ label: "AGG", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: EM.series.agg,
      fmt: v => fmt(v, 2) + "×" });
    return { dates: EM.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["em-show-emb", "em-show-emlc", "em-show-agg"].forEach(id =>
    $(id).addEventListener("change", () => emChart.draw()));
  emChart.draw();
  const assetRows = [["EMB (USD)", em.emb], ["EMLC (local)", em.emlc],
                     ["UUP (dólar)", em.uup], ["AGG", em.agg],
                     ["HYG", em.hyg]];
  $("em-asset-table").querySelector("tbody").innerHTML =
    assetRows.map(([name, a]) =>
      `<tr><td>${name}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 1)}%</td>` +
      `<td class="neg">${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${a.beta_uup === null ? "—" : fmt(a.beta_uup, 2)}</td></tr>`).join("");
  $("em-bucket-table").querySelector("tbody").innerHTML =
    EM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.emb_median_pct)}">${signed(b.emb_median_pct, 1)}%</td>` +
      `<td class="${cls(b.emlc_median_pct)}">${signed(b.emlc_median_pct, 1)}%</td>` +
      `<td>${signed(b.agg_median_pct, 1)}%</td>` +
      `<td>${fmt(b.emlc_pct_positive, 0)}%</td></tr>`).join("");
  $("em-facts").textContent =
    `Eras: 2010–2019 EMB ${signed(EM.eras[0].emb_pct, 0)}% contra EMLC ` +
    `${signed(EM.eras[0].emlc_pct, 0)}%; 2020–2022 ambos cayeron (EMB ` +
    `${signed(EM.eras[1].emb_pct, 0)}%, EMLC ${signed(EM.eras[1].emlc_pct, 0)}%: tipos ` +
    `US mandan sobre la divisa); desde 2023 EMB ${signed(EM.eras[2].emb_pct, 0)}% y ` +
    `EMLC ${signed(EM.eras[2].emlc_pct, 0)}% pese a dólar ` +
    `${signed(EM.eras[2].uup_pct, 0)}%. Corr. EMB-EMLC ${fmt(em.corr_emb_emlc, 2)}, ` +
    `EMB-AGG ${fmt(em.corr_emb_agg, 2)}, EMLC-HYG ${fmt(em.corr_emlc_hyg, 2)}: la ` +
    `moneda local se parece más a crédito que a bono soberano. Drawdowns mensuales ` +
    `EMB ${fmt(em.emb.max_dd_monthly_pct, 0)}% y EMLC ${fmt(em.emlc.max_dd_monthly_pct, 0)}%. ` +
    `Código: macro/em_debt_currency.py.`;

  /* ================= LXXII. Bitcoin: vol, correlación, recuperación ================= */
  const cv = CV.current;
  $("cv-intro").innerHTML =
    `Bitcoin al corte (${cv.asof}) cotiza ${fmt(cv.btc_price, 0)} USD, ` +
    `<strong>${fmt(cv.drawdown_now_pct, 0)}% bajo su máximo</strong> de ` +
    `${cv.ath_date.slice(0, 7)} (${fmt(cv.ath_price, 0)} USD) y sin recuperar. Su ` +
    `volatilidad realizada de 90 sesiones es ${fmt(cv.vol90_pct, 0)}% anualizada ` +
    `(mediana histórica ${fmt(cv.vol90_median_pct, 0)}%, máximo ` +
    `${fmt(cv.vol90_max_pct, 0)}% en ${cv.vol90_max_date.slice(0, 4)}): «tranquilo» ` +
    `para BTC sigue siendo 2–3× la bolsa. Y ya no es un activo isla: la correlación ` +
    `rodante 90 sesiones con QQQ es <strong>${fmt(cv.corr90, 2)}</strong> contra ` +
    `mediana ${fmt(cv.corr90_median, 2)} desde ${cv.start.slice(0, 4)}; antes de 2020 ` +
    `rondaba cero. Complementa la sección XXI, que medía diversificación.`;
  numbers("cv-numbers", [
    ["BTC vs máximo", fmt(cv.drawdown_now_pct, 0) + "%", "neg"],
    ["Volatilidad 90s", fmt(cv.vol90_pct, 0) + "%", ""],
    ["Corr. 90s con QQQ", fmt(cv.corr90, 2), ""],
    ["Mediana corr. 90s", fmt(cv.corr90_median, 2), ""],
  ]);
  function cryptoVolRow(vol90) {
    return nearest(CV.scenario_grid, "vol90_pct", vol90);
  }
  function renderCvScenario() {
    const r = cryptoVolRow(Number($("cv-scenario").value));
    $("cv-scenario-out").textContent = fmt(r.vol90_pct, 0) + "% vol";
    $("cv-readout").textContent =
      `Volatilidad 90 sesiones de ${fmt(r.vol90_pct, 0)}% = bucket «${r.bucket}» ` +
      `(${fmt(r.days, 0)} sesiones): BTC rindió mediano ` +
      `${signed(r.btc_fwd90_median_pct, 0)}% en las 90 sesiones siguientes, positivo ` +
      `el ${fmt(r.btc_fwd90_pct_positive, 0)}% de las veces (solapado a diario, ` +
      `dominado por pocas rachas). Volatilidad extrema ha sido más techo que suelo ` +
      `en esta muestra; volatilidad baja, más suelo que techo. Consulta histórica, ` +
      `no señal.`;
    return r.btc_fwd90_median_pct;
  }
  $("cv-scenario").addEventListener("input", renderCvScenario);
  $("cv-controls").addEventListener("submit", e => e.preventDefault());
  renderCvScenario();
  function renderCvNote() {
    $("cv-note").textContent = $("cv-show-vol").checked
      ? `${cv.start.slice(0, 4)} → ${cv.asof.slice(0, 7)} · semanal, vol realizada 90 sesiones %`
      : `${cv.start.slice(0, 4)} → ${cv.asof.slice(0, 7)} · semanal, correlación 90 sesiones BTC-QQQ`;
  }
  renderCvNote();
  const cvChart = makeChart($("cv-chart"), $("cv-tip"), $("cv-chart-readout"), () => {
    if ($("cv-show-vol").checked) {
      return { dates: CV.series.dates, zero: true,
        series: [{ label: "Vol 90s BTC", color: "#8c2f1b", width: 2.0,
          data: CV.series.vol90, fmt: v => fmt(v, 0) + "%" }],
        yFmt: v => fmt(v, 0) + "%" };
    }
    return { dates: CV.series.dates, zero: true,
      series: [{ label: "Corr. 90s BTC-QQQ", color: "#14532d", width: 2.2,
        data: CV.series.corr90, fmt: v => fmt(v, 2) }],
      yFmt: v => fmt(v, 1) };
  });
  $("cv-show-vol").addEventListener("change", () => {
    renderCvNote(); cvChart.draw();
  });
  cvChart.draw();
  $("cv-year-table").querySelector("tbody").innerHTML =
    CV.years.map(y =>
      `<tr><td>${y.year}</td>` +
      `<td class="${cls(y.btc_return_pct)}">${signed(y.btc_return_pct, 0)}%</td>` +
      `<td>${fmt(y.btc_vol_pct, 0)}%</td><td>${fmt(y.qqq_vol_pct, 0)}%</td>` +
      `<td>${fmt(y.corr_btc_qqq, 2)}</td></tr>`).join("");
  $("cv-episode-table").querySelector("tbody").innerHTML =
    CV.episodes.map(e =>
      `<tr><td>${e.peak_date}</td><td>${e.trough_date}</td>` +
      `<td class="neg">${fmt(e.depth_pct, 0)}%</td>` +
      `<td>${e.recovery_date || "sin recuperar"}</td>` +
      `<td>${fmt(e.days_peak_to_recovery, 0)}${e.recovered ? "" : " y contando"}</td></tr>`).join("");
  $("cv-facts").textContent =
    `Recuperación: ${fmt(cv.episodes_deeper_50, 0)} episodios peores que −50% desde ` +
    `${cv.start.slice(0, 4)}; el de 2017 tardó ${fmt(CV.episodes[0].days_peak_to_recovery, 0)} ` +
    `días pico→recuperación y el de 2021 ${fmt(CV.episodes[1].days_peak_to_recovery, 0)}: ` +
    `comprar el máximo ha costado ~3 años bajo el agua dos veces, y el episodio ` +
    `actual lleva ${fmt(CV.episodes[2].days_peak_to_recovery, 0)} días. Corr. diaria ` +
    `completa BTC-QQQ ${fmt(cv.corr_full_daily, 2)} con beta ${fmt(cv.beta_qqq_full, 2)}; ` +
    `corr. 90s sobre 0,5 solo el ${fmt(cv.pct_days_corr_above_05, 0)}% de las sesiones ` +
    `(máximo ${fmt(cv.corr90_max, 2)} en ${cv.corr90_max_date.slice(0, 7)}). Sin ` +
    `custodia, spreads de exchange ni impuestos. Código: risk/crypto_vol_regimes.py.`;

  window.FA_WAVE17 = { consumerCreditRow, corpProfitsRow, emDebtRow,
                       cryptoVolRow };
})();
