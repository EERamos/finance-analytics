"use strict";
/* Finance Analytics ola 7 — factores (XXIV, datos reales), escalera de
   bonos + prima realizada (XXV, datos reales + simulador), Fed model
   (XXVI, datos Shiller hasta 2023-06 + TNX actual) y secuencia/
   glidepaths (XXVII, modelo). Validado en tests/validate_wave7.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const FAC = window.FACTOR_DATA, LAD = window.LADDER_DATA,
        FED = window.FEDMODEL_DATA, GLI = window.GLIDEPATH_DATA;
  if (!FAC || !LAD || !FED || !GLI) {
    $("fac-intro").textContent = "No se pudieron cargar los datos de la ola 7. " +
      "Ejecuta strategies/factor_proxies.py, macro/bond_ladder.py, " +
      "valuation/fed_model.py y risk/sequence_glidepath.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
  const row = (rows, key, val) => rows.find(r => r[key] === val);

  /* tira de edición XXIV–XXVII */
  const iwm = row(FAC.rows, "ticker", "IWM"), iwd = row(FAC.rows, "ticker", "IWD"),
        iwf = row(FAC.rows, "ticker", "IWF"), spyF = row(FAC.rows, "ticker", "SPY");
  const ladP1 = LAD.shift_grid.find(g => g.shift_pp === 1);
  $("strip-factores").textContent =
    `IWD CAGR ${fmt(iwd.cagr_pct, 1)}% · IWF ${fmt(iwf.cagr_pct, 1)}% · SPY ${fmt(spyF.cagr_pct, 1)}% (desde 2000)`;
  $("strip-escalera").textContent =
    `+1 pp tipos: escalera ${signed(ladP1.ladder_change_pct, 1)}% · ingreso ${fmt(LAD.ladder_base.income_per_year, 0)}/año`;
  $("strip-fedmodel").textContent =
    `gap E/P−GS10 mediano ${signed(FED.gap_stats.median_pp, 1)} pp (1871–2023)`;
  $("strip-secuencia").textContent =
    `éxito 60/40 ${fmt(GLI.base.eq60.success_pct, 0)}% vs 100% acc. ${fmt(GLI.base.eq100.success_pct, 0)}% (modelo)`;

  /* ================= XXIV. Factores ================= */
  const last10 = FAC.windows[3];
  $("fac-intro").innerHTML =
    `En 26 años de proxies cotizados (${FAC.meta.common_start} → ${FAC.meta.cutoff}, ` +
    `retorno total) nadie le ganó al mercado: SPY <strong>${fmt(spyF.final_multiple, 2)}×, ` +
    `CAGR ${fmt(spyF.cagr_pct, 2)}%</strong>; small cap IWM ${fmt(iwm.final_multiple, 2)}× ` +
    `(${fmt(iwm.cagr_pct, 2)}%, vol ${fmt(iwm.vol_pct, 1)}%), valor IWD ` +
    `${fmt(iwd.final_multiple, 2)}× (${fmt(iwd.cagr_pct, 2)}%) y crecimiento IWF ` +
    `${fmt(iwf.final_multiple, 2)}× (${fmt(iwf.cagr_pct, 2)}%). El empate esconde el viaje: ` +
    `en los últimos 10 años IWF hizo ${signed(last10.IWF, 0)}% contra ${signed(last10.IWD, 0)}% ` +
    `de IWD, y el ratio valor/crecimiento está ${fmt(FAC.ratios.iwd_iwf.pct_from_max, 0)}% ` +
    `bajo su máximo de ${FAC.ratios.iwd_iwf.max_date}. Una prima que tarda décadas en ` +
    `aparecer — si aparece — es indistinguible de no tenerla para quien la cobra.`;
  $("fac-note").textContent = `${FAC.meta.common_start} → ${FAC.meta.cutoff} · retorno total ajustado`;
  const facChart = makeChart($("fac-chart"), $("fac-tip"), $("fac-readout"), () => {
    const series = [];
    if ($("fac-show-iwm").checked) series.push({ label: "IWM", color: "#b07d2b", width: 2,
      data: FAC.series.iwm, fmt: v => fmt(v, 2) + "×" });
    if ($("fac-show-iwd").checked) series.push({ label: "IWD", color: "#14532d", width: 2.2,
      data: FAC.series.iwd, fmt: v => fmt(v, 2) + "×" });
    if ($("fac-show-iwf").checked) series.push({ label: "IWF", color: "#3d5a80", width: 2,
      data: FAC.series.iwf, fmt: v => fmt(v, 2) + "×" });
    if ($("fac-show-spy").checked) series.push({ label: "SPY", color: "#8c2f1b", width: 1.6,
      data: FAC.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: FAC.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  ["fac-show-iwm", "fac-show-iwd", "fac-show-iwf", "fac-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => facChart.draw()));
  $("fac-controls").addEventListener("submit", e => e.preventDefault());
  facChart.draw();
  $("fac-caption").textContent =
    `Periodo común ${FAC.meta.common_start} → ${FAC.meta.cutoff} ` +
    `(${fmt(FAC.meta.sessions, 0)} sesiones). Alfa/beta OLS diaria vs SPY, rf = 0.`;
  $("fac-table").querySelector("tbody").innerHTML = FAC.rows.map(r =>
    `<tr${r.ticker === "SPY" ? ' class="hl"' : ""}><td>${r.label}</td>` +
    `<td>${fmt(r.final_multiple, 2)}×</td><td>${fmt(r.cagr_pct, 2)}%</td>` +
    `<td>${fmt(r.vol_pct, 1)}%</td><td>${fmt(r.sharpe, 2)}</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${r.beta_vs_spy == null ? "—" : fmt(r.beta_vs_spy, 2)}</td>` +
    `<td>${r.alpha_ann_pct == null ? "—" : signed(r.alpha_ann_pct, 2) + "%"}</td>` +
    `<td>${r.ticker === "SPY" ? "—" : fmt(FAC.rolling[r.ticker]["10y"].win_pct, 1) + "%"}</td></tr>`
  ).join("");
  const eraRows = FAC.eras.map(e => ({ name: e.era, ...e }))
    .concat(FAC.windows.slice(0, 3).map(w => ({ name: w.window, ...w })));
  $("fac-era-table").querySelector("tbody").innerHTML = eraRows.map(w =>
    `<tr><td>${w.name}</td>` + ["IWM", "IWD", "IWF", "SPY"].map(t =>
      `<td class="${w[t] < 0 ? "neg" : "pos"}">${signed(w[t], 1)}%</td>`).join("") + `</tr>`
  ).join("");
  $("fac-facts").textContent =
    `Ventanas rodantes de 10 años contra SPY: IWM gana el ` +
    `${fmt(FAC.rolling.IWM["10y"].win_pct, 1)}%, IWD el ${fmt(FAC.rolling.IWD["10y"].win_pct, 1)}% ` +
    `e IWF el ${fmt(FAC.rolling.IWF["10y"].win_pct, 1)}% (ventanas solapadas, dominadas por ` +
    `la última década). Tracking error vs SPY: IWM ${fmt(iwm.tracking_err_pct, 1)}% anual, ` +
    `IWD ${fmt(iwd.tracking_err_pct, 1)}%, IWF ${fmt(iwf.tracking_err_pct, 1)}%: inclinar es ` +
    `aceptar años de desviación. En 2022 el valor amortiguó (${signed(FAC.windows[2].IWD, 1)}% ` +
    `vs SPY ${signed(FAC.windows[2].SPY, 1)}%); en el COVID cayó más. ` +
    `Código: strategies/factor_proxies.py.`;

  /* ================= XXV. Escalera + prima realizada ================= */
  const shy = row(LAD.rows, "ticker", "SHY"), ief = row(LAD.rows, "ticker", "IEF"),
        tlt = row(LAD.rows, "ticker", "TLT");
  const rpI = LAD.realized_term_premium.IEF, rpT = LAD.realized_term_premium.TLT;
  $("lad-intro").innerHTML =
    `Al corte (${LAD.meta.cutoff}) la curva paga ${fmt(LAD.yields_pct["^IRX"], 2)}% a 3 meses, ` +
    `${fmt(LAD.yields_pct["^FVX"], 2)}% a 5 años, ${fmt(LAD.yields_pct["^TNX"], 2)}% a 10 y ` +
    `${fmt(LAD.yields_pct["^TYX"], 2)}% a 30. Una escalera equiponderada de esos tramos ` +
    `(modelo) rinde de media ${fmt(LAD.ladder_base.avg_yield_pct, 2)}% con duración ` +
    `${fmt(LAD.ladder_base.macaulay_years, 1)} años: si los tipos suben 1 pp en paralelo ` +
    `vale <strong>${signed(ladP1.ladder_change_pct, 1)}%</strong> menos, parecido al bono ` +
    `único a 10 años (${signed(ladP1.bullet10_change_pct, 1)}%). La escalera ordena ` +
    `vencimientos y reinversión; no es un escudo. Y la prima por plazo realizada desde ` +
    `2002 — exceso rodante de 3 años sobre SHY — fue mediana +${fmt(rpI.median_excess_ann_pct, 1)}% ` +
    `anual en IEF y +${fmt(rpT.median_excess_ann_pct, 1)}% en TLT, pero hoy va ` +
    `${signed(rpT.current_pct, 1)}% en TLT: cobrar plazo fue rentable en media y brutal ` +
    `en el tramo 2022–2023.`;
  const RUNGS = [[0.25, "^IRX"], [5, "^FVX"], [10, "^TNX"], [30, "^TYX"]];
  function bondPrice(face, coupon, years, ytm) {
    if (years < 1) return face / Math.pow(1 + ytm, years);
    let pv = 0;
    for (let i = 1; i <= years; i++)
      pv += (face * coupon + (i === years ? face : 0)) / Math.pow(1 + ytm, i);
    return pv;
  }
  function ladderValue(shiftPp) {
    const per = LAD.meta.capital / RUNGS.length;
    let total = 0;
    for (const [years, tick] of RUNGS) {
      const y0 = LAD.yields_pct[tick] / 100;
      const face = years < 1 ? per * Math.pow(1 + y0, years) : per;
      total += bondPrice(face, y0, years, y0 + shiftPp / 100);
    }
    const y10 = LAD.yields_pct["^TNX"] / 100;
    return { ladder: total,
             bullet: bondPrice(LAD.meta.capital, y10, 10, y10 + shiftPp / 100) };
  }
  function renderLadder() {
    const s = Number($("lad-shift").value);
    const v = ladderValue(s);
    const chg = (v.ladder / LAD.meta.capital - 1) * 100;
    const chgB = (v.bullet / LAD.meta.capital - 1) * 100;
    $("lad-shift-out").textContent = signed(s, 2) + " pp";
    const nums = [
      ["Valor escalera", fmt(v.ladder, 0), chg < 0 ? "neg" : "pos"],
      ["Cambio", signed(chg, 2) + "%", chg < 0 ? "neg" : "pos"],
      ["Bono único 10a", signed(chgB, 2) + "%", chgB < 0 ? "neg" : "pos"],
      ["Ingreso/año aprox.", fmt(LAD.ladder_base.income_per_year, 0), ""]];
    $("lad-numbers").innerHTML = nums.map(([k, val, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${val}</dd></div>`).join("");
    $("lad-readout").textContent =
      `Desplazamiento ${signed(s, 2)} pp: escalera ${fmt(v.ladder, 0)} ` +
      `(${signed(chg, 2)}%) vs bono único a 10 años ${fmt(v.bullet, 0)} (${signed(chgB, 2)}%). ` +
      `Mantener cada tramo a vencimiento devuelve el nominal (Tesoro, sin crédito en el ` +
      `modelo), pero el coste de oportunidad ya ocurrió.`;
    return v;
  }
  $("lad-shift").addEventListener("input", renderLadder);
  $("lad-controls").addEventListener("submit", e => e.preventDefault());
  renderLadder();
  $("lad-rungs-caption").textContent =
    `Tramos a la par con rendimientos reales del ${LAD.meta.cutoff}; cupón anual (modelo).`;
  $("lad-rungs-table").querySelector("tbody").innerHTML = LAD.ladder_base.rungs.map(r =>
    `<tr><td>${r.label}</td><td>${fmt(r.yield_pct, 2)}%</td><td>${fmt(r.value, 0)}</td>` +
    `<td>${fmt(r.income_per_year, 0)}</td><td>${fmt(r.macaulay, 2)} años</td></tr>`).join("");
  $("lad-note").textContent = `${LAD.meta.common_start} → ${LAD.meta.cutoff} · retorno total`;
  const ladChart = makeChart($("lad-chart"), $("lad-tip"), $("lad-chart-readout"), () => {
    const series = [];
    if ($("lad-show-shy").checked) series.push({ label: "SHY", color: "#7a7f72", width: 1.8,
      data: LAD.series.shy, fmt: v => fmt(v, 2) + "×" });
    if ($("lad-show-ief").checked) series.push({ label: "IEF", color: "#14532d", width: 2.2,
      data: LAD.series.ief, fmt: v => fmt(v, 2) + "×" });
    if ($("lad-show-tlt").checked) series.push({ label: "TLT", color: "#8c2f1b", width: 2,
      data: LAD.series.tlt, fmt: v => fmt(v, 2) + "×" });
    if ($("lad-show-spy").checked) series.push({ label: "SPY", color: "#3d5a80", width: 1.6,
      dash: [5, 4], data: LAD.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: LAD.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  ["lad-show-shy", "lad-show-ief", "lad-show-tlt", "lad-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => ladChart.draw()));
  ladChart.draw();
  $("lad-caption").textContent =
    `${LAD.meta.common_start} → ${LAD.meta.cutoff}. Exceso = prima por plazo realizada ` +
    `ex post (rodante 3a vs SHY), no prima esperada de modelo.`;
  $("lad-table").querySelector("tbody").innerHTML = LAD.rows.map(r =>
    `<tr><td>${r.label}</td><td>${fmt(r.final_multiple, 2)}×</td>` +
    `<td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct, 1)}%</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${LAD.corr_vs_spy[r.ticker] == null ? "—" : fmt(LAD.corr_vs_spy[r.ticker], 2)}</td>` +
    `<td>${LAD.realized_term_premium[r.ticker] ?
      signed(LAD.realized_term_premium[r.ticker].median_excess_ann_pct, 2) + "%/año" : "—"}</td></tr>`
  ).join("");
  $("lad-facts").textContent =
    `Desde 2002: SHY ${fmt(shy.final_multiple, 2)}× (DD ${fmt(shy.max_dd_pct, 1)}%), IEF ` +
    `${fmt(ief.final_multiple, 2)}× (${fmt(ief.max_dd_pct, 1)}%), TLT ${fmt(tlt.final_multiple, 2)}× ` +
    `(${fmt(tlt.max_dd_pct, 1)}%): el tramo largo pagó casi lo mismo que el intermedio con el ` +
    `doble de drawdown. En la GFC TLT hizo ${signed(LAD.windows[0].TLT, 1)}% y en 2022 ` +
    `${signed(LAD.windows[2].TLT, 1)}%. Exceso 3a positivo el ${fmt(rpI.positive_pct, 0)}% (IEF) / ` +
    `${fmt(rpT.positive_pct, 0)}% (TLT) de las ventanas; peor ventana TLT ` +
    `${signed(rpT.worst_pct, 1)}%/año terminada en ${rpT.worst_end}. ` +
    `Código: macro/bond_ladder.py.`;

  /* ================= XXVI. Fed model ================= */
  const era82 = FED.eras[2], q1 = FED.quintiles_10y[0], q5 = FED.quintiles_10y[4];
  $("fed-intro").innerHTML =
    `El «Fed model» dice que las acciones están baratas si el earnings yield (E/P) supera ` +
    `al rendimiento del bono a 10 años. Con datos de Shiller (${FED.meta.shiller_first} → ` +
    `${FED.meta.shiller_last_ey}, ${fmt(FED.meta.months, 0)} meses; el archivo público ` +
    `termina ahí y no se inventa el E/P actual) el gap E/P − GS10 fue positivo el ` +
    `${fmt(FED.gap_stats.positive_pct, 0)}% de los meses, con mediana ` +
    `${signed(FED.gap_stats.median_pp, 2)} pp. Pero en 1982–1999 fue positivo solo el ` +
    `${fmt(era82.gap_positive_pct, 1)}% del tiempo — «caro» durante 18 años de mercado ` +
    `alcista — y el quintil de gap más bajo aun así entregó ${fmt(q1.fwd_real_ann_pct, 1)}% ` +
    `real anual a 10 años, contra ${fmt(q5.fwd_real_ann_pct, 1)}% del quintil más alto. ` +
    `El gap ordena algo (corr. ${fmt(FED.forward_corr["10y"].corr, 2)} con el retorno real ` +
    `a 10 años); como regla binaria de asignación, es una trampa: compara un flujo real ` +
    `que crece con un cupón nominal que no.`;
  const fedNums = [
    ["Gap mediano 1871–2023", signed(FED.gap_stats.median_pp, 2) + " pp", ""],
    ["Último Shiller " + FED.last_shiller.date.slice(0, 7),
     signed(FED.last_shiller.gap_pp, 2) + " pp", ""],
    ["Bono 10a hoy (" + FED.meta.tnx_cutoff + ")", fmt(FED.current_bond.tnx_pct, 2) + "%", ""],
    ["P/E que igualaría al bono", fmt(FED.current_bond.implied_pe_to_match, 1) + "×", ""]];
  $("fed-numbers").innerHTML = fedNums.map(([k, v, c]) =>
    `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  $("fed-note").textContent = "Shiller mensual, fin de año · E hasta 2023-06";
  const fedDates = FED.series.years.map(String);
  const fedChart = makeChart($("fed-chart"), $("fed-tip"), $("fed-readout"), () => ({
    dates: fedDates, zero: true, yFmt: v => fmt(v, 0) + "%",
    series: [
      { label: "E/P", color: "#14532d", width: 2.2, data: FED.series.ey_pct,
        fmt: v => fmt(v, 2) + "%" },
      { label: "GS10", color: "#8c2f1b", width: 2, data: FED.series.gs10_pct,
        fmt: v => fmt(v, 2) + "%" },
      { label: "1/CAPE", color: "#3d5a80", width: 1.4, dash: [5, 4],
        data: FED.series.cape_yield_pct, fmt: v => fmt(v, 2) + "%" }],
  }));
  fedChart.draw();
  $("fed-era-caption").textContent = "Gap = E/P − GS10, mensual (Shiller).";
  $("fed-era-table").querySelector("tbody").innerHTML = FED.eras.map(e =>
    `<tr><td>${e.era}</td><td class="${e.gap_median_pp < 0 ? "neg" : "pos"}">` +
    `${signed(e.gap_median_pp, 2)} pp</td><td>${fmt(e.gap_positive_pct, 1)}%</td>` +
    `<td>${fmt(e.ey_median_pct, 2)}%</td><td>${fmt(e.gs10_median_pct, 2)}%</td></tr>`).join("");
  $("fed-quint-table").querySelector("tbody").innerHTML = FED.quintiles_10y.map(q =>
    `<tr><td>Q${q.quintile}</td><td>${signed(q.gap_min_pp, 2)} a ${signed(q.gap_max_pp, 2)}</td>` +
    `<td>${fmt(q.n, 0)}</td><td>${fmt(q.fwd_real_ann_pct, 2)}%</td></tr>`).join("");
  $("fed-facts").textContent =
    `Extremos del gap: ${signed(FED.gap_stats.max_pp, 2)} pp (${FED.gap_stats.max_date}) y ` +
    `${signed(FED.gap_stats.min_pp, 2)} pp (${FED.gap_stats.min_date}). Correlación gap→retorno ` +
    `real posterior: 1a ${fmt(FED.forward_corr["1y"].corr, 2)}, 5a ` +
    `${fmt(FED.forward_corr["5y"].corr, 2)}, 10a ${fmt(FED.forward_corr["10y"].corr, 2)} ` +
    `(ventanas solapadas: la significancia ingenua exagera). La relación no es monótona por ` +
    `quintiles y el «gap justo» depende de inflación y crecimiento esperados, que el modelo ` +
    `no contiene. Hoy el bono paga ${fmt(FED.current_bond.tnx_pct, 2)}%: para igualarlo, el ` +
    `mercado necesitaría E/P de ${fmt(FED.current_bond.ey_needed_pct, 2)}% (P/E ` +
    `${fmt(FED.current_bond.implied_pe_to_match, 1)}×) — aritmética, no veredicto. ` +
    `Código: valuation/fed_model.py.`;

  /* ================= XXVII. Secuencia y glidepaths (modelo) ================= */
  const seq = GLI.sequence_demo.orders;
  $("gli-intro").innerHTML =
    `<strong>Modelo etiquetado</strong> (sin datos de mercado): con retiro del 4% a 30 años, ` +
    `el estático 60/40 acierta el <strong>${fmt(GLI.base.eq60.success_pct, 1)}%</strong> de ` +
    `las trayectorias, el decreciente 80→40 el ${fmt(GLI.base.down.success_pct, 1)}%, el ` +
    `creciente 40→80 el ${fmt(GLI.base.up.success_pct, 1)}% y el 100% acciones solo el ` +
    `${fmt(GLI.base.eq100.success_pct, 1)}% — aunque su mediana final ` +
    `(${fmt(GLI.base.eq100.median_final, 0)}) supera a la del 60/40 ` +
    `(${fmt(GLI.base.eq60.median_final, 0)}). Éxito y riqueza mediana tiran en direcciones ` +
    `opuestas. Y la secuencia manda: el mismo conjunto de retornos (−30%, −20%, +8%×28) ` +
    `deja ${fmt(seq.bad_first.final_with_withdrawal, 0)} si lo malo viene primero y ` +
    `${fmt(seq.good_first.final_with_withdrawal, 0)} si viene al final, con idéntico ` +
    `${fmt(seq.bad_first.final_no_withdrawal, 0)} sin retiros.`;
  const GLIDE_W = { eq100: [1, 1], eq60: [0.6, 0.6], eq40: [0.4, 0.4],
                    down: [0.8, 0.4], up: [0.4, 0.8] };
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function simulateGlide(key, rate, years = 30, paths = GLI.meta.paths,
                         seed = GLI.meta.seed) {
    const rand = mulberry32(seed);
    const normal = () => {
      const u = Math.max(rand(), 1e-12), v = rand();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    };
    const rho = GLI.meta.rho, sq = Math.sqrt(1 - rho * rho);
    const shocks = [];
    for (let p = 0; p < paths; p++) {
      const path = [];
      for (let y = 0; y < years; y++) {
        const z1 = normal(), z2 = normal();
        path.push([z1, rho * z1 + sq * z2]);
      }
      shocks.push(path);
    }
    const dE = Math.log1p(0.05) - 0.5 * 0.17 ** 2;
    const dB = Math.log1p(0.015) - 0.5 * 0.06 ** 2;
    const [w0, w1] = GLIDE_W[key];
    let ruined = 0;
    const finals = [];
    for (let p = 0; p < paths; p++) {
      let bal = 100, alive = true;
      for (let yr = 1; yr <= years; yr++) {
        if (!alive) break;
        bal -= rate * 100;
        if (bal < 0) { alive = false; ruined++; bal = 0; break; }
        const we = years <= 1 ? w0 : w0 + (w1 - w0) * (yr - 1) / (years - 1);
        const [ze, zb] = shocks[p][yr - 1];
        const r = we * (Math.exp(dE + 0.17 * ze) - 1) +
                  (1 - we) * (Math.exp(dB + 0.06 * zb) - 1);
        bal *= (1 + r);
      }
      finals.push(alive ? bal : 0);
    }
    finals.sort((a, b) => a - b);
    const pctOf = p => finals[Math.min(paths - 1, Math.floor(p * paths))];
    return { success_pct: 100 * (1 - ruined / paths),
             median_final: pctOf(0.50), p10_final: pctOf(0.10),
             p90_final: pctOf(0.90) };
  }
  function renderGlide() {
    let rate = Number($("gli-rate").value);
    if (!GLI.grid.some(g => g.withdrawal_rate_pct === rate)) rate = 4;
    $("gli-rate-out").textContent = fmt(rate, 1) + "%";
    const rows = GLI.grid.filter(g => g.withdrawal_rate_pct === rate);
    const get = k => rows.find(g => g.key === k);
    const nums = [["60/40 estático", get("eq60")], ["Decreciente 80→40", get("down")],
                  ["Creciente 40→80", get("up")], ["100% acciones", get("eq100")]]
      .map(([k, g]) => [k, fmt(g.success_pct, 1) + "% éxito", ""]);
    $("gli-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    $("gli-readout").textContent =
      `Retiro ${fmt(rate, 1)}% a 30 años (rejilla precalculada, mismos shocks): ` +
      `60/40 ${fmt(get("eq60").success_pct, 1)}%, decreciente ` +
      `${fmt(get("down").success_pct, 1)}%, creciente ${fmt(get("up").success_pct, 1)}%, ` +
      `100% acciones ${fmt(get("eq100").success_pct, 1)}%, 40/60 ` +
      `${fmt(get("eq40").success_pct, 1)}%. Mover el retiro mueve más que el glidepath.`;
    $("gli-caption").textContent =
      `Retiro ${fmt(rate, 1)}%, 30 años, ${fmt(GLI.meta.paths, 0)} trayectorias, ` +
      `semilla ${GLI.meta.seed}. Modelo lognormal real.`;
    $("gli-table").querySelector("tbody").innerHTML = rows.map(g =>
      `<tr><td>${GLI.base[g.key].label}</td><td>${fmt(g.success_pct, 1)}%</td>` +
      `<td>${fmt(g.median_final, 1)}</td><td>${fmt(g.p10_final, 1)}</td>` +
      `<td>${fmt(g.p90_final, 1)}</td></tr>`).join("");
    return rows;
  }
  $("gli-rate").addEventListener("input", renderGlide);
  $("gli-controls").addEventListener("submit", e => e.preventDefault());
  renderGlide();
  const gliDates = Array.from({ length: 31 }, (_, i) => String(i));
  const gliChart = makeChart($("gli-chart"), $("gli-tip"), $("gli-chart-readout"), () => ({
    dates: gliDates, yFmt: v => fmt(v, 0),
    series: [
      { label: "60/40 p90", color: "#7a7f72", width: 1.4, dash: [2, 3],
        data: GLI.base_fans.eq60.p90, fmt: v => fmt(v, 0) },
      { label: "60/40 p50", color: "#14532d", width: 2.2,
        data: GLI.base_fans.eq60.p50, fmt: v => fmt(v, 0) },
      { label: "80→40 p50", color: "#b07d2b", width: 2,
        data: GLI.base_fans.down.p50, fmt: v => fmt(v, 0) },
      { label: "60/40 p10", color: "#8c2f1b", width: 1.4, dash: [5, 4],
        data: GLI.base_fans.eq60.p10, fmt: v => fmt(v, 0) }],
  }));
  gliChart.draw();
  const seqLabels = { bad_first: "Lo malo primero (−30%, −20%, +8%…)",
                      constant: "Constante (misma media geométrica)",
                      good_first: "Lo malo al final (…+8%, −20%, −30%)" };
  $("gli-seq-table").querySelector("tbody").innerHTML =
    ["bad_first", "constant", "good_first"].map(k =>
      `<tr><td>${seqLabels[k]}</td><td>${fmt(seq[k].final_with_withdrawal, 2)}</td>` +
      `<td>${fmt(seq[k].final_no_withdrawal, 2)}</td></tr>`).join("");
  const g3 = GLI.grid.find(g => g.key === "eq60" && g.withdrawal_rate_pct === 3);
  const g5 = GLI.grid.find(g => g.key === "eq60" && g.withdrawal_rate_pct === 5);
  $("gli-facts").textContent =
    `Sensibilidad: 60/40 con retiro 3% acierta ${fmt(g3.success_pct, 1)}% y con 5% ` +
    `${fmt(g5.success_pct, 1)}% — el gasto domina al glidepath. El creciente 40→80 ` +
    `protege la secuencia temprana (menos acciones cuando el saldo es mayor) a cambio ` +
    `de mediana menor que el decreciente. Sin valoración inicial, inflación separada, ` +
    `impuestos, pensión ni ajuste de gasto: aritmética de secuencia, no un plan. ` +
    `Código: risk/sequence_glidepath.py.`;

  window.FA_WAVE7 = { ladderValue, simulateGlide };
})();
