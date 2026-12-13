"""Páginas HTML de la serie backtests. Todos los números vienen de `data`
(el cálculo de build_backtests.py); aquí solo vive el texto."""
from pathlib import Path

HEAD = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Finance Analytics</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,700;9..144,900&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=IBM+Plex+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../style.css"></head>
<body>
<header class="masthead"><div class="mast-row"><p class="mast-name">Finance&nbsp;Analytics</p>
<p class="mast-meta">Eduardo Ramos, CFA</p><p class="mast-meta">Datos hasta {cutoff}</p></div>
<nav class="mast-nav" aria-label="Secciones"><a href="../index.html">Inicio</a>
<a href="index.html">Backtests</a> <a href="dca-vs-lump-sum.html">DCA vs lump sum</a>
<a href="cartera-60-40.html">60/40</a> <a href="oro.html">Oro</a>
<a href="usd-mxn.html">USD/MXN</a></nav></header>
<main id="contenido">
"""

FOOT = """
<p class="disclaimer"><strong>Aviso:</strong> análisis y educación, no es
asesoramiento de inversión. Rentabilidad pasada no garantiza rentabilidad
futura. Datos: Yahoo Finance vía yfinance, corte {cutoff}. Código reproducible
en <span class="mono">backtests/build_backtests.py</span>.</p>
</main>
<script src="backtests-data.js"></script>
<script src="backtests.js"></script>
<script>{script}</script>
</body></html>
"""


def big(items):
    return ('<div class="big-numbers">' + "".join(
        f"<div><strong>{v}</strong><span>{label}</span></div>"
        for v, label in items) + "</div>")


def canvas(cid, label):
    return (f'<canvas id="{cid}" width="960" height="420" '
            f'style="width:100%" role="img" aria-label="{label}"></canvas>')


def write_pages(out: Path, d: dict) -> None:
    cut = d["meta"]["cutoff"]
    pages = {}

    # ---------- índice ----------
    dca, p, o, m = d["dca"]["horizons"]["12"], d["p6040"], d["oro"], d["mxn"]
    pages["index.html"] = HEAD.format(
        title="Backtests honestos", cutoff=cut,
        desc="Cuatro backtests con datos reales, costes dentro y límites escritos: DCA vs lump sum, 60/40, oro y USD/MXN.") + f"""
<p class="hero-kicker">Serie · backtests honestos</p>
<h1>Cuatro preguntas de siempre, con los costes dentro</h1>
<p class="lede">Cada backtest de esta serie usa datos reales de Yahoo Finance,
cobra 10 puntos básicos por operación (0.10%), deja el efectivo en espera
ganando 0% y escribe sus límites al final. Sin eso, un backtest es un anuncio.</p>
<h2>Las cuatro preguntas</h2>
<ul>
<li><a href="dca-vs-lump-sum.html">¿De golpe o poco a poco?</a> Invertir todo
el primer día ganó en el {dca['lump_win_pct']}% de {dca['windows']} ventanas de
12 meses en SPY desde {dca['first_start'][:4]}. La ventaja mediana fue de
{dca['median_diff_pct']:+.1f}%, y la peor ventana para el de golpe fue
{dca['worst_for_lump']['diff_pct']:.0f}%.</li>
<li><a href="cartera-60-40.html">¿Sigue vivo el 60/40?</a> SPY/TLT rebalanceado
cada año: {p['stats']['rebalanceado']['final_multiple']:.2f}× desde
{p['stats']['rebalanceado']['start'][:4]}, peor caída
{p['stats']['rebalanceado']['max_dd_pct']:.0f}%. En 2022 cayó
{p['year_2022']['rebalanceado']:.0f}% en un año: acciones y bonos largos
cayeron juntos.</li>
<li><a href="oro.html">¿Y el oro?</a> GLD hizo {o['stats']['gld']['final_multiple']:.2f}×
desde {o['stats']['gld']['start'][:4]} con una caída máxima de
{o['stats']['gld']['max_dd_pct']:.0f}%. Añadir 10% de oro al 60/40 cambió el
resultado a {o['stats']['p6040_oro']['final_multiple']:.2f}× contra
{o['stats']['p6040']['final_multiple']:.2f}× sin oro, en la misma ventana.</li>
<li><a href="usd-mxn.html">¿Cuánto se deprecia el peso?</a> El dólar pasó de
{m['spot_start']:.2f} a {m['spot_end']:.2f} pesos desde {m['start'][:4]}:
{m['depreciation_cagr_pct']:.1f}% al año en promedio, con años de
{m['worst_12m']['pct']:.0f}% y años de apreciación fuerte.</li>
</ul>
<details><summary>Metodología común y límites</summary>
<p>Fuente: {d['meta']['source']}. Corte común {cut}: es la última sesión en
que cotizaron los ETF; una cotización de tipo de cambio de fin de semana
posterior se descartó para alinear las series. Coste de 10 pb por operación,
efectivo al 0%, sin impuestos ni comisiones de custodia. El Sharpe usa tasa
libre de riesgo cero y solo sirve para comparar series entre sí. Una sola
fuente gratuita, sin contraste con una segunda. Cada página detalla su
metodología y lo que su resultado no prueba.</p></details>
""" + FOOT.format(cutoff=cut, script="")

    # ---------- DCA ----------
    h36, h60 = d["dca"]["horizons"]["36"], d["dca"]["horizons"]["60"]
    pages["dca-vs-lump-sum.html"] = HEAD.format(
        title="DCA vs lump sum en SPY", cutoff=cut,
        desc="Invertir de golpe contra aportar cada mes en SPY: cientos de ventanas reales desde 1993, con costes.") + f"""
<p class="hero-kicker">Backtest · SPY desde 1993</p>
<h1>De golpe ganó el {dca['lump_win_pct']:.0f}% de las veces. El resto dolió.</h1>
<p class="lede">Tienes el dinero hoy. ¿Lo metes todo en SPY o lo repartes en
12 compras mensuales? Probé las dos cosas en cada mes posible desde
{dca['first_start'][:4]}: {dca['windows']} ventanas. Invertir de golpe
(lump sum) terminó con más dinero en el {dca['lump_win_pct']}% de ellas.
La ventaja mediana fue pequeña, {dca['median_diff_pct']:+.1f}%. Cuando perdió,
perdió feo: la peor ventana dejó {dca['worst_for_lump']['diff_pct']:.0f}%
menos que repartir, empezando en {dca['worst_for_lump']['start']}.</p>
{big([(f"{dca['lump_win_pct']}%", f"ventanas de 12 meses que ganó el lump sum ({dca['windows']} ventanas)"),
      (f"{dca['median_diff_pct']:+.1f}%", "ventaja mediana del lump sum sobre DCA"),
      (f"{dca['worst_for_lump']['diff_pct']:.0f}%", f"peor ventana para el lump sum (desde {dca['worst_for_lump']['start']})"),
      (f"{h60['lump_win_pct']}%", f"ventanas de 60 meses que ganó el lump sum ({h60['windows']} ventanas)")])}
<h2>La distribución completa, no solo el promedio</h2>
<p>Cada barra cuenta ventanas según cuánto más (verde, a la derecha) o menos
(rojo) dejó el lump sum frente a repartir en 12 meses. Elige el horizonte:</p>
<p><button data-h="12">12 meses</button> <button data-h="36">36 meses</button>
<button data-h="60">60 meses</button></p>
{canvas("hist", "Histograma de la diferencia entre lump sum y DCA por ventana")}
<p class="fig-note" id="hist-note"></p>
<h2>Cuanto más tardas en entrar, más cuesta</h2>
<div id="tabla"></div>
<p>Con 36 meses de reparto el lump sum ganó el {h36['lump_win_pct']}% de las
ventanas y con 60 meses el {h60['lump_win_pct']}%. Tiene lógica: el mercado
subió la mayor parte del tiempo, y cada mes en efectivo fue un mes sin cobrar
esa subida. El DCA compra tranquilidad, y la tranquilidad tiene precio. Ese
precio, medido como la ventaja mediana del lump sum, fue de {abs(dca['median_diff_pct']):.1f}% en el plan de
12 meses.</p>
<p>Ojo con la comparación: esto supone que ya tienes todo el dinero el primer
día. Si tu dinero llega mes a mes con el sueldo, no hay decisión que tomar:
aportar cada mes es lo único posible, y eso no es DCA como estrategia, es
ahorrar.</p>
<details><summary>Metodología y límites</summary>
<p>SPY con precios ajustados por dividendos (Yahoo Finance vía yfinance),
cierres de fin de mes desde {dca['first_start']} hasta el corte {cut}. En cada
ventana: lump sum invierte el total el primer cierre; DCA invierte 1,000
dólares en cada cierre mensual del horizonte. Ambos se valoran al cierre del
mes final. Cada compra paga 10 pb; el efectivo en espera gana 0% (con tasas
altas eso castiga al DCA más de lo justo: en los años noventa y en 2023-2025
el efectivo sí pagaba). Sin impuestos. Las ventanas se solapan, así que no
son {dca['windows']} experimentos independientes: son el mismo mercado contado
muchas veces. Un solo activo y un país que tuvo tres décadas buenas. El
resultado describe ese pasado, no promete el siguiente.</p></details>
""" + FOOT.format(cutoff=cut, script="""
const D=window.BACKTESTS_DATA.dca.horizons;
function show(h){const r=D[h];btHist('hist',r.hist_edges,r.hist_counts);
document.getElementById('hist-note').textContent='Horizonte '+h+' meses · '+r.windows+
' ventanas desde '+r.first_start+' · lump sum ganó el '+r.lump_win_pct+
'% · mediana '+(r.median_diff_pct>0?'+':'')+r.median_diff_pct+'% · percentil 10 '+
r.p10_diff_pct+'% · percentil 90 +'+r.p90_diff_pct+'%. Fuente: Yahoo Finance, corte """ + cut + """ .';}
document.querySelectorAll('button[data-h]').forEach(b=>b.onclick=()=>show(b.dataset.h));
show('12');
btTable('tabla',['Horizonte','Ventanas','Ganó lump sum','Mediana','P10','P90','Peor ventana'],
['12','36','60'].map(h=>{const r=D[h];return[h+' meses',r.windows,r.lump_win_pct+'%',
(r.median_diff_pct>0?'+':'')+r.median_diff_pct+'%',r.p10_diff_pct+'%','+'+r.p90_diff_pct+'%',
r.worst_for_lump.diff_pct+'% ('+r.worst_for_lump.start+')']}));
""")

    # ---------- 60/40 ----------
    s = p["stats"]
    pages["cartera-60-40.html"] = HEAD.format(
        title="Cartera 60/40 SPY/TLT con rebalanceo anual", cutoff=cut,
        desc="60% SPY y 40% bonos largos del Tesoro (TLT), rebalanceo anual con costes, desde 2002.") + f"""
<p class="hero-kicker">Backtest · SPY/TLT desde {s['rebalanceado']['start'][:4]}</p>
<h1>El 60/40 aguantó 2008. En 2022 no hubo dónde esconderse.</h1>
<p class="lede">60% acciones (SPY) y 40% bonos largos del Tesoro (TLT),
rebalanceado cada enero, convirtió 1 dólar en
{s['rebalanceado']['final_multiple']:.2f} desde {s['rebalanceado']['start']}.
SPY solo hizo {s['spy']['final_multiple']:.2f}×. El precio de la calma fue
rentabilidad; la calma, a cambio, fue real: peor caída de
{s['rebalanceado']['max_dd_pct']:.0f}% contra {s['spy']['max_dd_pct']:.0f}%
de SPY solo. Hasta 2022, cuando la cartera perdió
{p['year_2022']['rebalanceado']:.0f}% en un año porque los bonos largos
cayeron {p['year_2022']['tlt']:.0f}% al mismo tiempo que las acciones.</p>
{big([(f"{s['rebalanceado']['final_multiple']:.2f}×", f"60/40 rebalanceado, CAGR {s['rebalanceado']['cagr_pct']:.1f}%"),
      (f"{s['spy']['final_multiple']:.2f}×", f"SPY solo, CAGR {s['spy']['cagr_pct']:.1f}%"),
      (f"{s['rebalanceado']['max_dd_pct']:.0f}%", "peor caída del 60/40"),
      (f"{p['year_2022']['rebalanceado']:.0f}%", "el 60/40 en 2022, su peor año")])}
<h2>100 dólares en {s['rebalanceado']['start'][:4]}, escala logarítmica</h2>
{canvas("chart", "Crecimiento de 100 dólares en 60/40, SPY y TLT")}
<p class="fig-note">Semanal, dividendos reinvertidos, coste de 10 pb sobre el
rebalanceo anual (rotación media {p['turnover_per_year']*100:.1f}% de la cartera
al año). Pasa el cursor para ver valores. Fuente: Yahoo Finance, corte {cut}.</p>
<h2>Rebalancear contra dejar correr</h2>
<div id="tabla"></div>
<p>Sin rebalancear, la cartera terminó {s['sin_rebalancear']['final_multiple']:.2f}×
y con {p['drift_spy_weight_end_pct']:.0f}% en acciones: dejó de ser un 60/40
sin que nadie lo decidiera. Rebalancear no es una máquina de rentabilidad
extra; es la forma de que la cartera siga siendo la que elegiste. En esta
ventana costó rentabilidad, porque cada enero vendió acciones para volver a
comprar bonos que rindieron menos. Lo que compró fue otra cosa: que el riesgo
de la cartera en 2022 fuera el de un 60/40 y no el de un casi 90/10.</p>
<p>TLT no es "los bonos" en general: son bonos del Tesoro de más de 20 años,
el extremo largo y volátil de la curva. Un 60/40 clásico con bonos agregados
de plazo medio habría caído menos en 2022 y protegido menos en 2008. Aquí se
usa TLT porque es el proxy largo con historia desde 2002 y porque su
comportamiento extremo deja el mecanismo a la vista. La correlación diaria
SPY-TLT en toda la ventana fue {p['corr_spy_tlt']:.2f}, un promedio que
esconde que en 2022 fue positiva.</p>
<h2>Año por año</h2>
{canvas("years", "Retorno anual del 60/40 rebalanceado")}
<p class="fig-note">Retorno de cada año natural del 60/40 rebalanceado; 2026 va hasta el corte.</p>
<details><summary>Metodología y límites</summary>
<p>SPY y TLT con precios ajustados (Yahoo Finance vía yfinance), ventana común
{s['rebalanceado']['start']} a {cut}: TLT no existe antes de 2002, así que el
60/40 de los años setenta y ochenta, con inflación y tasas subiendo durante
años, no está en esta muestra. Rebalanceo en la primera sesión de cada año,
coste de 10 pb sobre la rotación y 10 pb iniciales; sin impuestos (rebalancear
en una cuenta gravable genera eventos fiscales que aquí no existen). Sharpe
con tasa libre de riesgo cero. El resultado depende de una ventana donde las
tasas bajaron durante casi dos décadas, viento de cola para TLT que no se
puede dar por hecho otra vez.</p></details>
""" + FOOT.format(cutoff=cut, script="""
const D=window.BACKTESTS_DATA.p6040;
btLine('chart',D.chart.dates,[
{label:'60/40 rebalanceado',values:D.chart.series.rebalanceado,color:'#14532d',width:3},
{label:'60/40 sin rebalancear',values:D.chart.series.sin_rebalancear,color:'#c98a2b'},
{label:'SPY solo',values:D.chart.series.spy,color:'#191d17'},
{label:'TLT solo',values:D.chart.series.tlt,color:'#5b6abf'}],{log:true});
const names={rebalanceado:'60/40 rebalanceado',sin_rebalancear:'60/40 sin rebalancear',spy:'SPY solo',tlt:'TLT solo'};
btTable('tabla',['Cartera','Múltiplo','CAGR','Volatilidad','Peor caída','Sharpe (rf=0)','2022'],
Object.keys(names).map(k=>{const s=D.stats[k];return[names[k],s.final_multiple.toFixed(2)+'×',
s.cagr_pct+'%',s.vol_pct+'%',s.max_dd_pct+'%',s.sharpe,D.year_2022[k]+'%']}));
const yrs=Object.keys(D.calendar.rebalanceado);
btBars('years',yrs,yrs.map(y=>D.calendar.rebalanceado[y]));
""")

    # ---------- Oro ----------
    so, cr = o["stats"], o["crises"]
    pages["oro.html"] = HEAD.format(
        title="Oro (GLD) solo y dentro del 60/40", cutoff=cut,
        desc="GLD desde 2004 contra SPY y como 10% de una cartera 60/40, con costes y crisis incluidas.") + f"""
<p class="hero-kicker">Backtest · GLD desde {so['gld']['start'][:4]}</p>
<h1>El oro rindió como acciones. Y cayó como acciones.</h1>
<p class="lede">GLD convirtió 1 dólar en {so['gld']['final_multiple']:.2f} desde
{so['gld']['start']}, un CAGR de {so['gld']['cagr_pct']:.1f}% que compite con
el {so['spy']['cagr_pct']:.1f}% de SPY en la misma ventana. El camino no fue
tranquilo: caída máxima de {so['gld']['max_dd_pct']:.0f}% y volatilidad de
{so['gld']['vol_pct']:.0f}%. El oro no paga dividendos ni intereses; todo el
retorno vino de que alguien pagó más por la onza después.</p>
{big([(f"{so['gld']['final_multiple']:.2f}×", f"GLD, CAGR {so['gld']['cagr_pct']:.1f}% desde {so['gld']['start'][:4]}"),
      (f"{so['spy']['final_multiple']:.2f}×", f"SPY en la misma ventana, CAGR {so['spy']['cagr_pct']:.1f}%"),
      (f"{so['gld']['max_dd_pct']:.0f}%", "peor caída de GLD"),
      (f"{o['corr_gld_spy']:.2f}", "correlación diaria GLD-SPY")])}
<h2>100 dólares en {so['gld']['start'][:4]}, escala logarítmica</h2>
{canvas("chart", "Crecimiento de 100 dólares en GLD, SPY y carteras 60/40 con y sin oro")}
<p class="fig-note">Semanal, coste de 10 pb por operación y en cada rebalanceo
anual. Pasa el cursor para ver valores. Fuente: Yahoo Finance, corte {cut}.</p>
<h2>Meter 10% de oro en el 60/40</h2>
<div id="tabla"></div>
<p>La cartera 54/36/10 (acciones, bonos largos, oro) terminó
{so['p6040_oro']['final_multiple']:.2f}× contra {so['p6040']['final_multiple']:.2f}×
del 60/40 pelado, con peor caída de {so['p6040_oro']['max_dd_pct']:.0f}%
contra {so['p6040']['max_dd_pct']:.0f}%. La correlación diaria del oro con SPY
fue {o['corr_gld_spy']:.2f} y con TLT {o['corr_gld_tlt']:.2f}: se mueve a su
aire, y eso es lo que una cartera le pide. Que en esta ventana además rindiera
mucho es la parte que no se puede extrapolar; el oro venía de dos décadas
flojas cuando GLD nació en 2004.</p>
<h2>En las crisis, según la crisis</h2>
<div id="crisis"></div>
<p>En la crisis financiera el oro subió mientras SPY se desplomaba. En el
desplome de 2020 cayó menos que SPY pero cayó. En 2022, el año de la
inflación, perdió {abs(cr['ano_2022']['GLD']):.0f}%: protegió contra el
{abs(cr['ano_2022']['TLT']):.0f}% de los bonos largos, no contra todo.</p>
<details><summary>Metodología y límites</summary>
<p>GLD, SPY y TLT con precios ajustados (Yahoo Finance vía yfinance), ventana
común {so['gld']['start']} a {cut}: GLD no existe antes de noviembre de 2004,
así que los años setenta, la mejor década histórica del oro, y los ochenta y
noventa, de las peores, quedan fuera. GLD cobra su comisión dentro del precio
y tiene costes de custodia que un lingote no tiene, y al revés. Rebalanceo
anual con coste de 10 pb sobre la rotación (rotación media
{o['turnover_per_year']*100:.1f}% al año en la cartera con oro); sin impuestos,
y ojo: en varios países el oro físico y los ETF de oro tributan distinto que
las acciones. Sharpe con tasa libre de riesgo cero.</p></details>
""" + FOOT.format(cutoff=cut, script="""
const D=window.BACKTESTS_DATA.oro;
btLine('chart',D.chart.dates,[
{label:'GLD',values:D.chart.series.gld,color:'#c98a2b',width:3},
{label:'SPY',values:D.chart.series.spy,color:'#191d17'},
{label:'60/40',values:D.chart.series.p6040,color:'#14532d'},
{label:'54/36/10 con oro',values:D.chart.series.p6040_oro,color:'#8c2f1b'}],{log:true});
const names={gld:'GLD solo',spy:'SPY solo',p6040:'60/40 SPY/TLT',p6040_oro:'54/36/10 con oro'};
btTable('tabla',['Cartera','Múltiplo','CAGR','Volatilidad','Peor caída','Sharpe (rf=0)'],
Object.keys(names).map(k=>{const s=D.stats[k];return[names[k],s.final_multiple.toFixed(2)+'×',
s.cagr_pct+'%',s.vol_pct+'%',s.max_dd_pct+'%',s.sharpe]}));
const cn={gfc_2008_09_a_2009_03:'Crisis financiera sep-2008 a mar-2009',
covid_2020_02_19_a_03_23:'COVID 19-feb a 23-mar-2020',ano_2022:'Año 2022'};
btTable('crisis',['Episodio','SPY','TLT','GLD'],Object.keys(cn).map(k=>
[cn[k],D.crises[k].SPY+'%',D.crises[k].TLT+'%',D.crises[k].GLD+'%']));
""")

    # ---------- USD/MXN ----------
    pages["usd-mxn.html"] = HEAD.format(
        title="USD/MXN: cuánto se deprecia el peso", cutoff=cut,
        desc="Tipo de cambio USD/MXN desde 2003: depreciación media, peores años y qué le hace a una inversión en SPY.") + f"""
<p class="hero-kicker">Backtest · USD/MXN desde {m['start'][:4]}</p>
<h1>El peso se depreció {m['depreciation_cagr_pct']:.1f}% al año. El promedio esconde el susto.</h1>
<p class="lede">El dólar costaba {m['spot_start']:.2f} pesos en {m['start']} y
{m['spot_end']:.2f} al corte {cut}. Eso es una depreciación media del peso de
{m['depreciation_cagr_pct']:.1f}% anual durante más de dos décadas. Pero nadie
vivió el promedio: en el peor tramo de 12 meses el dólar subió
{m['worst_12m']['pct']:.0f}% (hasta {m['worst_12m']['end']}) y en el mejor
para el peso bajó {abs(m['best_12m']['pct']):.0f}% (hasta {m['best_12m']['end']}).
La volatilidad anual del tipo de cambio fue {m['vol_pct']:.0f}%.</p>
{big([(f"{m['spot_start']:.2f} → {m['spot_end']:.2f}", f"pesos por dólar, {m['start'][:4]} a {cut[:4]}"),
      (f"{m['depreciation_cagr_pct']:.1f}%", "depreciación media anual del peso"),
      (f"+{m['worst_12m']['pct']:.0f}%", f"peor subida del dólar en 12 meses (hasta {m['worst_12m']['end']})"),
      (f"{m['spot_max']['value']:.2f}", f"máximo del dólar ({m['spot_max']['date']})")])}
<h2>Pesos por dólar, rebased a 100 en {m['start'][:4]}</h2>
{canvas("chart", "Tipo de cambio USD/MXN rebased a 100")}
<p class="fig-note">Spot MXN=X de Yahoo Finance, semanal. Subir aquí es el peso
perdiendo valor. Pasa el cursor para ver valores. Corte {cut}.</p>
<h2>Año por año: la depreciación llega en golpes</h2>
{canvas("years", "Cambio anual del tipo de cambio USD/MXN")}
<p class="fig-note">Cambio del spot en cada año natural (2026 hasta el corte). Verde: el dólar subió
(el peso se depreció). Rojo: el peso se apreció.</p>
<h2>Lo que le hace a una inversión en dólares</h2>
{canvas("spy", "SPY en dólares contra SPY medido en pesos")}
<p class="fig-note">SPY rebased a 100 en {m['start'][:4]}, medido en dólares y
en pesos (precio por tipo de cambio). Sin costes de conversión.</p>
<p>Medido en pesos, SPY hizo {m['spy_mxn_stats']['final_multiple']:.2f}×
(CAGR {m['spy_mxn_stats']['cagr_pct']:.1f}%) contra
{m['spy_usd_stats']['final_multiple']:.2f}× en dólares
({m['spy_usd_stats']['cagr_pct']:.1f}%). La diferencia es el tipo de cambio
trabajando a favor del inversionista mexicano, porque el peso se depreció.
También trabajó en contra en los años de peso fuerte, y la volatilidad en
pesos fue {m['spy_mxn_stats']['vol_pct']:.0f}% contra
{m['spy_usd_stats']['vol_pct']:.0f}% en dólares. En ventanas rodantes de 5
años, la depreciación acumulada mediana fue {m['roll5_median_pct']:.0f}% y el
percentil 90 llegó a {m['roll5_p90_pct']:.0f}%.</p>
<details><summary>Metodología y límites</summary>
<p>Spot USD/MXN del ticker MXN=X de Yahoo Finance vía yfinance, de {m['start']}
a {cut} (se descartó una cotización FX posterior al corte para alinear con los
ETF). Es el tipo de cambio interbancario de referencia, no el que te da el
banco o la casa de cambio: comprar dólares de verdad cuesta un spread que aquí
no está. Guardar dólares en efectivo no es esta gráfica: el efectivo en pesos
habría ganado la tasa de Cetes y el efectivo en dólares la tasa en dólares, y
esa diferencia de tasas explica buena parte de la depreciación media. Aquí el
efectivo gana 0% en ambas monedas, así que esto mide el tipo de cambio, no el
retorno de una estrategia. SPY en pesos multiplica el precio ajustado de SPY
por el spot, sin costes de conversión ni impuestos. La serie empieza en 2003:
la crisis de 1994-95, la peor del peso moderno, no está en la muestra.</p></details>
""" + FOOT.format(cutoff=cut, script="""
const D=window.BACKTESTS_DATA.mxn;
btLine('chart',D.chart_spot.dates,[{label:'USD/MXN (100 = inicio)',
values:D.chart_spot.series.spot,color:'#8c2f1b',width:3}],{});
const yrs=Object.keys(D.calendar);
btBars('years',yrs,yrs.map(y=>D.calendar[y]));
btLine('spy',D.chart_spy.dates,[
{label:'SPY en USD',values:D.chart_spy.series.spy_usd,color:'#191d17'},
{label:'SPY en MXN',values:D.chart_spy.series.spy_mxn,color:'#14532d',width:3}],{log:true});
""")

    for name, html in pages.items():
        (out / name).write_text(html)
