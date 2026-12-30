# R19.4 — dictamen de evaluación interna

Informe WSL `/mnt/c/Estrategia SVM Quant/Datos/R19_4_resultados_20261229_215514/informe_R19_4.json`.
SHA-256 9a1effde6353e2266fe72a7fb8fa579eaf1d7bb3be3f63e73c4bcbefa3e7de26.
Código c14c7fad4f3785b406714a361e4eabb5ca7511b5b6214263c7632fb4bb9530cd.
20 ajustes y cuatro cortes, 80220/88976/97705/106438 filas, estado
INTERNAL_SHARED_COMPLETE. Sin evaluación exterior ni acceso a la reserva.
Informe y referencias cotejados; verificar seis CSV físicamente en Ubuntu.

H5 G frente a L, rango completo BID >=40 pips: +0,1824 pp observado;
IC99 [-0,3899;0,7628] pp, bloques cuatro semanas. Cota adversa -0,7928
pp (IC99 [-1,4414;-0,1299]); favorable +1,1765 pp (IC99
[0,4298;1,9613]). Límites superiores favorables de dos/ocho semanas
1,9338 y 1,9557 pp, inferiores al margen de 2 pp. Insuficiencia práctica
interna, no promoción. Potencia proyectada al margen 100% en observados,
condicional a predicciones fijas y transportabilidad. Brier ratio observado
1,000639, extremo adverso 1,256309. Coincidencia 3474/3910; 60 aciertos
solo G, 53 solo L, 73 contrastes no resueltos. 2/3 años positivos y 3/5
fases estrictamente positivas; omitir 2017 invierte signo.
Sesgo G +3,126 pp (extremos +0,246 y +5,489 pp), ECE 3,221 pp.
IC95 sesgo observado [1,735;4,494] pp, extremo superior [4,166;6,825] pp.
Calibración no supera guardas. CRPS media simple siete pares
L 6,743921 pips y G 6,752140 pips (+0,122%). L y G muy próximos.

| Objetivo | L observados | G observados |
|---|---:|---:|
| 10 | 3761/3771 | 3756/3770 |
| 20 | 3435/3737 | 3450/3749 |
| 30 | 2611/3731 | 2627/3726 |
| 40 | 1683/3700 | 1693/3705 |

Alertas p40>=0,70: G 752/941 (79,91%), 983 emitidas/3910 (25,14%),
precisión en todas alertas acotada [76,50;80,77]%. L 734/909 (80,75%),
952/3910 (24,35%). Comparación descriptiva; no confundir diferencias de
denominadores con H5. PRE1/PRE2 métricas G idénticas en informe; las
características provienen de barras completas M5–H1 y fases cerradas.
No concluir latencia operativa a partir de esta igualdad; falta certificar
reloj original y semántica de minutos. H5 PRE2 siete no existe porque
faltan pesos B0 EURUSD. C122 y B0 intactos, sin cambio de repertorio.

Manuel autoriza documentación y preparación de evaluación retrospectiva
R19.5 con las cinco hipótesis del protocolo original, sin rescatar
resultados internos por cambios de selección. La potencia previa H1 y H4
y conjunta H2–H4 insuficiente impide promoción conforme a las guardas
aunque un punto exterior sea positivo. H5 interno se cierra como señal
prácticamente insuficiente; el contraste exterior previsto se conserva
como evidencia retrospectiva. No confirmar con 2020–24. Mantener 2025–26
cerrados. Solicitar autorización independiente antes de los 175 ajustes.
