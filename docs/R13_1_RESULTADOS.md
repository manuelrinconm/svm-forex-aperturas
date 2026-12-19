# R13.1 — Caracterización estadística de la asimetría bilateral

**Fecha:** 19 de diciembre de 2026. **Estado:** ejecutado, exploratorio. Protocolo registrado en commit `1a44738ba20e1e204387f63391683c54a49c0316`. EUR/USD BID M1, cinco fases propias, 2016–2024. No se usaron etiquetas ni precios de 2025–26 para este laboratorio. Se mantienen los candidatos de R12.1.

## Definición y universo

U = máximo − apertura, D = apertura − mínimo, R = U+D. A=(U−D)/R. A=+0.5 corresponde a 75% de amplitud alcista y 25% bajista. A=−0.5 es lo inverso. La variable es retrospectiva, se calcula con la fase completa; no representa el orden de llegada, el cierre ni la adversidad previa. Los retrocesos internos no alteran la definición vigente de adversidad contra la apertura.

Se contrastan las etiquetas históricas R10.1 con la reconstrucción M1 R12.2. 11.637 fases completas, ninguna de amplitud cero, 25 empates. 11.237 elegibles comunes con R09.1, 4.788 de arranque 2016–19 y 6.449 de evaluación retrospectiva 2020–24. Las ventanas M1 nuevas solo contienen minutos cerrados al instante de apertura y deben ser completas. Se conserva la interpretación temporal del proveedor, aún provisional.

## Hallazgos descriptivos

| Fase | n | Media A | Dominante alcista (sin empates) | Asimetría ≥ 0.5 |
|---|---:|---:|---:|---:|
| TK |2333|-0.0022|49.61%|55.68%|
| TK+LD |2332|0.0481|52.86%|57.68%|
| LD |2326|-0.0503|46.45%|58.60%|
| LD+NY |2319|0.0317|51.71%|56.75%|
| NY |2327|0.0257|52.48%|57.15%|
| Global |11637|0.0106|50.62%|57.17%|

Mediana |A|=0.5728, es decir, la mediana de la fracción dominante es 78.64%. P10/P90 de A: −0.8492/+0.8662. Alta asimetría por fase, con poca inclinación global a un sentido. Correlación de magnitud R y |A|=0.1461, de R y A=0.0043. La magnitud ayuda modestamente a describir la intensidad del desequilibrio, no su signo. Esta relación usa magnitud realizada y no se puede usar como predictor.

## Variables previas

Correlación Pearson centrada por fase dentro de cada periodo. Los cierres cercanos a máximos previos tienden a ir asociados con A posterior más bajo; los cercanos a mínimos, con A más alto. Efecto pequeño, no causal. Las cinco primeras variables del orden exploratorio:

| Variable | 2016–19 | 2020–24 | Años externos con mismo signo |
|---|---:|---:|---:|
| Posición cierre 30 min |−0.0751|−0.0538|5/5|
| Posición cierre 15 min |−0.0713|−0.0578|5/5|
| Retorno/rango 15 min |−0.0627|−0.0393|4/5|
| Retorno/rango 30 min |−0.0591|−0.0430|5/5|
| Posición cierre 60 min |−0.0519|−0.0476|5/5|

Persistencia de signo de A en 2020–24 (pares no empatados): 49.55% para fase anterior, 50.01% dos fases atrás, 49.82% tres atrás, 50.32% última fase del mismo tipo. No se observa persistencia útil simple. Estos diagnósticos son correlacionales, no pruebas de superioridad tras multiplicidad.

## Piloto fijo walk-forward

| Modelo | MSE A | MAE A | Acierto signo (empates excluidos) | MAE medio U/D (pips) |
|---|---:|---:|---:|---:|
| Simetría |0.39258|0.55105|50.00%*|10.02481|
| Media fase/duración contraída |0.39144|0.55002|52.04%|10.01209|
| Ridge calendario |0.39170|0.55018|51.74%|10.01704|
| Ridge calendario + variables firmadas |0.39074|0.54870|52.89%|10.00163|

*La simetría no emite signo; se asigna 0.5 por abstención para este diagnóstico. No es tasa de operaciones ni probabilidad calibrada. Las medianas puntuales U/D usan R50 RAW de D1 constante entre candidatos y no representan la distribución SIM_R50 validada.

Ridge direccional vs simetría: Δ MSE A −0.00184, IC95 nominal [−0.00373, +0.00007]; Δ MAE A −0.00235 [−0.00391, −0.00079]; Δ MAE bilateral −0.02318 pips [−0.04186, −0.00410]. Mejora puntual de 0.23% en MAE bilateral. Frente a Ridge calendario, Δ MAE bilateral −0.01541 [−0.03192, +0.00010]; frente a media contraída de fase, −0.01046 [−0.03019, +0.00838]. No acredita valor incremental robusto en magnitudes contra los controles de calendario. Acierto de signo por año: 52.93%, 54.16%, 52.63%, 51.98%, 52.73%. MSE A empeora en 2024 frente a simetría. Intervalos nominales, no corregidos por múltiples comparaciones; resultados exploratorios de datos reutilizados. No promover modelo.

## Dictamen y continuación

R13.1 muestra una asimetría real y frecuente y una hipótesis nueva de reversión local con señales pequeñas. La continuidad de dirección de 1–3 fases, por sí sola, no parece útil. El trabajo anterior R10.3 ya predecía U/R (transformación afín de A); la novedad aquí son los atributos firmados M1 y la separación explícita de señal direccional y magnitud. El bloque C122 era predominantemente de amplitud/actividad, con algunos descriptores de dirección previa. No se concluye que el cambio de variable objetivo sea suficiente.

R13.2 estudiará de forma controlada el retorno normalizado, posición en rango, distancia a máximos/mínimos, pendiente, RSI, desequilibrio de cuerpos y mechas, y sus relaciones por temporalidad y fase, incorporando controles de magnitud/actividad. Evaluación expansiva 2016–24 y ablación de grupos, sin acceso a 2025–26 para elegir candidatos. Antes de afirmar superioridad bilateral, comparar distribuciones conjuntas que preservan dependencia U+D, pinball marginal, Brier por lado y calibración contra SIM_R50 y un control asimétrico de calendario. Una validación final requiere un periodo aún no evaluado. No backtest económico.

## Reproducción

`analizar_asimetria.py` usa NumPy, pandas y scikit-learn, más fuentes locales R10_1/resultados/excursiones.csv, R09_1_tensores/muestras.csv (prefijo elegible), R09_distribucion/resultados/predicciones.csv y el resultado de la reconstrucción independiente R12_2/tmp (agenda.csv, t.npy y b.npy). Ejecutar desde una carpeta con esa estructura con `python R13_1/analizar_asimetria.py --root . --out R13_1/resultados`. Las cotizaciones y arreglos M1 no se incluyen en GitHub ni en el paquete de resultados. Los archivos agregados y el programa permiten auditar el cálculo; reproducirlo exige esas entradas locales ya certificadas.
