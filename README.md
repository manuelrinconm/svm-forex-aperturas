## Continuidad vigente R16.14-B0 — 21 de diciembre de 2026

**Leer primero [guía de continuidad y ratificación de Manuel](docs/PROJECT_TRACKER_HANDOFF.md).** La etapa R16.14-B0 de potencia conjunta está concluida y Manuel ratificó dos líneas: validación prospectiva geométrica GEOM_R50 (mínimo dos años completos) e investigación de mejora incremental frente al control DIST_ATR. Siguiente: R16.14-B1 (protocolo y preflight); línea incremental R16.15 en diseño. El prospectivo no está iniciado. No reentrenar el candidato congelado ni abrir nuevas etiquetas, adquisición, calentamiento o trading sin las autorizaciones específicas. Los apartados históricos siguientes conservan sus cortes originales.

[Dictamen R16.14-B0](docs/R16_14_B0_DICTAMEN_POTENCIA.md) · [Congelación R16.14-A](docs/R16_14_A_DICTAMEN_GEOM_R50.md) · [Integración R16.13](docs/R16_13_INTEGRACION_EVIDENCIA.md).

## R14.6-B — Adaptador y bitácora (2026-12-19)

[Protocolo](docs/R14_6_B_PROTOCOLO.md) · [Resultados](docs/R14_6_B_RESULTADOS.md). PASS técnico 31 verificaciones; paridad C122 11.237 × 122 (2016–24), SQLite con reinicio/rollback y rechazo de futuro, duplicidad y revisiones. Motor, pesos y estado calentado intactos; sin medición predictiva. R14.6-C: adquisición certificada BID M1, reloj/recepción, sello externo y brecha desde 8 dic; prospectivo BLOQUEADO.

## R14.6-A — Calentamiento autorizado (2026-12-19)

[Protocolo](docs/R14_6_A_PROTOCOLO.md) · [Resultados](docs/R14_6_A_RESULTADOS.md). PASS: 2.520 fases registradas, 2.504 trayectorias completas, 2 parciales sólo scores, 14 sin prefijo. Pesos intactos, sin reentrenamiento ni evaluación 2025–26. Estado al 2026-12-07 22:00 UTC. R14.6-B: adaptador autónomo C03–C122 y bitácora persistente; brecha desde 8 dic pendiente, prospectivo bloqueado.

## R14.5 — Congelación y auditoría (2026-12-19)

[Resultados](docs/R14_5_RESULTADOS.md) · [Protocolo](docs/R14_5_PROTOCOLO.md) · [Contrato](docs/R14_5_CONTRATO.md). PASS reproducción de 6.449 fases y 40.329 eventos CLEAN por modelo; estado a cierre 2024 congelado. No se evaluaron 2025–26 en R14.5. Prospectivo BLOQUEADO: adaptador C03–C122, bitácora y autorización explícita de calentamiento sin evaluación ni reentrenamiento; R14.6 siguiente. No operar en vivo.

## R14.4 — Recorrido significativo pendiente (2026-12-19)

[Resultados](docs/R14_4_RESULTADOS.md) · [Protocolo](docs/R14_4_PROTOCOLO.md). HIST_TRAY vs SCALE64: 10/12 gates Brier; 1/12 selección (5min, >=10 pips pendientes, 360/937=38,42%, mediana 14,9). Selecciones >=20/30 no superan gates. Próximo R14.5 propuesto: congelación/auditoría y plan prospectivo, sin redefinir adverso ni escoger otra política retrospectivamente. I+D 2016–24.

## R14.3 — Selección por objetivo (2026-12-19)

[Resultados](docs/R14_3_RESULTADOS.md) · [Protocolo](docs/R14_3_PROTOCOLO.md). HIST_TRAY supera SIMPLE64 en Brier CLEAN en los cuatro horizontes (3,10–8,10%); 3/16 selecciones pasan, pero medianas de recorrido pendiente 3,5/3,2/7,5 pips; asimetría incremental no demostrada. Próximo R14.4: alcance limpio condicionado a magnitud pendiente y control de igual escala, sin modificar apertura. I+D 2016–24.

## R14.2 — Alcance pendiente (2026-12-19)

[Resultados y continuidad](docs/R14_2_RESULTADOS.md) · [Protocolo](docs/R14_2_PROTOCOLO.md). HIST_TRAY permanece como referencia; LOG/HGB no superan los 16 gates. Siguiente: R14.3, valor incremental contra referencia simple condicionada y selección por objetivo. I+D 2016–24.

> **R14.1 · 19 de diciembre de 2026** · [Protocolo](docs/R14_1_PROTOCOLO.md) · [Resultados](docs/R14_1_RESULTADOS.md). 6.449 fases. A 30 min MAE total 8,015 pips, acierto lado dominante total 70,47%, futuro 50,43%; KNN/HGB no superan HIST_R50 futuro. Actualización de extremos descriptiva, no capacidad operativa. R14.2 propuesto: extensión de objetivo pendiente, sin cambiar entrada original. 2025–26 excluidos.

> **R13.4 · 19 de diciembre de 2026** · [Protocolo](docs/R13_4_PROTOCOLO.md) · [Resultados](docs/R13_4_RESULTADOS.md). 5.150 fases 2021–24, tres políticas selectivas causales. Mejor acierto 54,95% en 19,61% de fases; ninguna supera criterios estadísticos/materiales. Cerrar asimetría preapertura como no demostrada, conservar SIM_R50. R14.1 propuesta actualización posterior a apertura, pendiente decisión de Manuel. 2025–26 no utilizados en R13.

> **R13.3 · 19 de diciembre de 2026** · [Protocolo](docs/R13_3_PROTOCOLO.md) · [Resultados](docs/R13_3_RESULTADOS.md). 6.449 fases 2020–24. Orientación LOG mejora pinball 0,172%, sin superar IC simultáneo ni calendario; intensidad HGB no mejora. Mantener SIM_R50. Siguiente R13.4: prueba selectiva con abstención, sin usar 2025–26 para ajustar.

> **R13.2 · 19 de diciembre de 2026** · [Protocolo](docs/R13_2_PROTOCOLO.md) · [Resultados](docs/R13_2_RESULTADOS.md). 245 indicadores M5–H4; 6.449 fases walk-forward. Las asociaciones de reversión M5 son débiles. Ridge ampliado empeora y HGB no supera los controles. Mantener SIM_R50 y R13.1 como piloto. Siguiente: R13.3, modelar intensidad y signo por separado y distribución por pares con peso asimétrico, sin ajuste sobre 2025–26.

> **R13.1 · 19 de diciembre de 2026** · [Protocolo](docs/R13_1_PROTOCOLO.md) · [Resultados](docs/R13_1_RESULTADOS.md). Asimetría bilateral frecuente (57,17% con |A|≥0,5). Señal exploratoria débil de reversión local previa; Ridge direccional no supera robustamente controles de fase en MAE bilateral. Mantener SIM_R50. Siguiente R13.2: ampliar y someter a ablación características firmadas, sin usar 2025–26 para elegir candidatos.

> **R10.4 · 19 de diciembre de 2026** · [Probabilidad de lado dominante](docs/R10_4_RESULTADOS.md). Logística/HGB no mejoran Brier sobre referencias; réplica pendiente. [R10.3 réplica](docs/R10_3_RESULTADOS.md) confirma reparto aprendido sin mejora. Siguiente R10.5: distribución bilateral, sin asumir dirección predecible. R09.8 adversidad pendiente.

> **R10.3 · 19 de diciembre de 2026** · [Reparto bilateral con escala fija](docs/R10_3_RESULTADOS.md). C11/C122 no superan división simétrica (réplica pendiente); [R10.2 réplica](docs/R10_2_RESULTADOS.md) también confirma ausencia de ventaja robusta de regresores independientes. Siguiente R10.4, probabilidad del lado dominante, sin confundir adversidad. R09.8 pendiente.

> **R10.1 · 19 de diciembre de 2026** · [Caracterización bilateral U/D y paridad M1](docs/R10_1_EXCURSIONES_BILATERALES.md). 11.637 fases completas, 11.237 elegibles, ambas excursiones desde apertura. Siguiente R10.2: modelos independientes. [R09-D3 réplica](docs/R09_D3_RESULTADOS.md) cierra búsqueda exploratoria de amplitud total; C122 Q_FASE252 retenido como candidato, no validación prospectiva. Adversidad R09.8 pendiente.

> **R09-D2 · 19 de diciembre de 2026** · [Calibración temporal y réplica Ubuntu](docs/R09_D2_RESULTADOS.md). C122 corregido por fase mejora pinball e IS80/50 frente a RAW; candidato de desarrollo, no validación prospectiva. Siguiente recomendado: una prueba acotada por actividad previa, R09-D3, antes de excursiones bilaterales. R09.8 de adversidad sigue pendiente.

> **R09-D1 · 19 de diciembre de 2026** · [Distribución condicional de amplitud y réplica Ubuntu](docs/R09_D1_DISTRIBUCION_AMPLITUD.md). C122 mejora pinball, C11 conserva mejor cobertura central. Siguiente en esta línea: R09-D2, calibración temporal. R09.8 de adversidad sigue pendiente.

> **Definición vigente de adversidad · 19 de diciembre de 2026** · [Aclaración y verificación de compatibilidad de los experimentos](docs/revision_r09_7/DEFINICION_ADVERSIDAD.md). Para V3.1 y los nuevos estudios de trayectoria, la adversidad es exclusivamente la distancia contraria a la entrada fija. Los retrocesos internos del lado favorable no cuentan. Las calificaciones V1/V2/V3 históricas conservan sus objetivos originales. Los modelos R05–R09.7 predicen amplitud total. R09.8 queda pendiente.

> **Continuidad R09.7 · 19 de diciembre de 2026** · [Auditoría científica integral](docs/revision_r09_7/INFORME.md) · [Evidencia y reproducción](docs/revision_r09_7/EVIDENCIA.md). La señal más sólida corresponde a la magnitud. R08 ya examinó 2025–2026. El siguiente experimento propuesto, R09.8, medirá si el historial permite anticipar la adversidad además del alcance del objetivo.

> **Continuidad L11.6** · [Matrices cada 15 minutos](docs/L11_6_MATRICES_15MIN.md). Encoder PCA por instante y Ridge no mejoran AP frente a geometría20. Siguiente: ablación de geometría y/o encoder temporal compacto que conserve orden, sin abrir reserva.

> **Continuidad L11.5 — 17 diciembre 2026** · [Piloto matricial 15 × 15](docs/L11_5_MATRICES_PRELIMINAR.md). Matrices técnicas a tres instantes por sesión, PCA/Ridge: no mejora incremental robusta frente a geometría20 y control de contracción. Próximo candidato: resolución 15/30 min y representación temporal compacta; sin abrir reserva.

> **Continuidad L11.4 — 17 diciembre 2026** · [Memoria multisesión V3](docs/L11_4_MULTISESION_V3.md). Geometría de 20 sesiones misma plaza mejora AP exploratoria; híbrido reduce MAE levemente; selector cronológico no demuestra mejora robusta. Siguiente: ablación de geometría, referencias dinámicas reforzadas y evaluación incremental, sin abrir reserva.

> **Continuidad L11.3 — 17 diciembre 2026** · [Exploración no supervisada V3](docs/L11_3_NO_SUPERVISADO_V3.md). PCA, K-Means y GMM ejecutados sobre 36 X previas; grupos reproducibles pero solapados y sin mejora robusta frente a media20. Siguiente: ampliar X multiescala y perfilado contrastivo alta/baja Q, sin abrir reserva ni reoptimizar V3.

> **Continuidad L11 (17 diciembre 2026)** · [Piloto predictivo retrospectivo V3](docs/L11_PILOTO_PREDICTIVO_V3.md). L11.1 y primer piloto L11.2 ejecutados localmente: 3.574 sesiones evaluadas por anticipación (30/60 min). Media de últimas 20 Q es referencia dinámica fuerte; SVM inicial no la supera. Siguiente: L11.3, señales complementarias y evaluación cronológica frente a referencias dinámicas; sin abrir reserva 2025–2026. No confundir con validación confirmatoria.

> **Continuidad del 17 de diciembre de 2026 — jornadas completas V3** · [C03: cierre integrado, especificación y siguiente paso L11](docs/C03_CIERRE_INTEGRADO_V3.md).
>
> La línea experimental de jornadas completas ya tiene una V3 candidata congelada y reproducida localmente sobre 2016–2024. El siguiente paso de investigación retrospectiva es L11.1 (variables previas a la apertura). C03 oficial, certificación externa y validación confirmatoria siguen pendientes; no abrir reserva 2025–2026 ni interpretar el índice como rentabilidad. Se conservan debajo las instrucciones históricas del diseño C01 y del objetivo anterior de 30 minutos.

> **Continuidad del 15 de diciembre de 2026** · [Diseño C01 de jornadas completas](docs/caracterizacion_integral_c01/README.md) · [Dictamen científico](docs/caracterizacion_integral_c01/DICTAMEN_CIENTIFICO.pdf) · [Siguiente tarea C02.1](docs/caracterizacion_integral_c01/HOJA_DE_RUTA.md)
>
> La prioridad vigente es describir Tokio, Londres, Nueva York y sus traslapes. El primer desarrollo propuesto es el calendario sin precios. Las instrucciones de la fase inicial se conservan a continuación como antecedente. No habilitan lecturas históricas, calificación, predicción ni operaciones.

# SVM Forex Aperturas

Fase 1 — medición retrospectiva del potencial observable de aperturas del EUR/USD con OHLC M1.

**No es una estrategia de ejecución ni un bot.** No calcula ganancias, no genera órdenes, no predice dirección y no emplea volumen. La puntuación 0–100 es un índice descriptivo del recorrido, no una probabilidad.

## Objetivo

Calificar cada evento de Tokio (09:00 local), Londres (08:00 local) y Nueva York (08:00 local) mediante los 30 minutos posteriores. El índice mide magnitud, eficiencia, retrocesos y continuidad del avance. Se conservan la puntuación global y la mejor puntuación entre el intervalo global y cinco intervalos de 10 minutos, con signo independiente.

## Estructura

- `potencial_eurusd.py`: algoritmo de la investigación, conservado sin cambios.
- `analizar_aperturas.py`: lector de OHLC, auditoría de cobertura, ejecución por fecha/sesión, CSV, JSON e informe HTML.
- `tests/test_aperturas.py`: 14 pruebas unitarias reproducibles.
- `docs/`: los dos documentos de investigación que sustentan la propuesta.
- `examples/piloto_2015/`: resultado descriptivo de un piloto con cinco eventos completos; no incluye el CSV histórico original.

## Ejecutar

Python 3.10 o superior y base IANA de zonas horarias disponible (en Ubuntu, tzdata del sistema). Sin otras dependencias.

```bash
python -m unittest discover -s tests -v
python potencial_eurusd.py
```

Para el archivo BID de dos días del piloto, con cabecera Time (EET), OHLC y comas decimales no entrecomilladas:

```bash
python analizar_aperturas.py \
  --csv 'data/EURUSD_1 Min_Bid_2015.02.05_2015.02.07.csv' \
  --formato eet-coma --zona Europe/Helsinki --sello inicio --lado bid \
  --inicio 2015-02-05 --fin 2015-02-06 --salida outputs/piloto
```

Para un CSV normalizado con encabezado timestamp,open,high,low,close y decimales con punto: `--formato iso-ohlc`. Es obligatorio declarar la zona de los sellos sin offset, el lado y si el sello es inicio o cierre de barra. Los argumentos de fecha son inclusivos y representan fechas locales de cada evento. No mezclar proveedores ni lado de cotización.

## Resultados de la prueba inicial

| Fecha de sesión | Plaza | Presencia | Global | Rango pips | Mejor tramo |
|---|---|---:|---:|---:|---|
| 2015-02-05 | Tokio | no observable | — | — | — |
| 2015-02-05 | Londres | 32,48 | 32,48 | 21,6 | 0–30 |
| 2015-02-05 | Nueva York | 26,33 | 8,32 | 30,9 | 20–30 |
| 2015-02-06 | Tokio | 4,11 | 4,11 | 4,8 | 0–30 |
| 2015-02-06 | Londres | 28,06 | 0,00 | 16,3 | 5–15 |
| 2015-02-06 | Nueva York | 17,83 | 12,18 | 24,2 | 5–15 |

14/14 pruebas unitarias aprobadas. Se leyeron 2600 minutos únicos de un único CSV BID, con una apertura no observable íntegramente fuera de cobertura. No se clasificaron oportunidades "altas" o "bajas": hacen falta las 60 fechas completas anteriores previstas para los percentiles móviles. El piloto toma EET en febrero de 2015 como UTC+2 y la hora como inicio de vela; verificar la semántica de la exportación antes de generalizar.

## Límites y siguiente fase

La prueba técnica demuestra que el programa puede medir trayectorias reales, no que el índice capte oportunidades rentables. Validar visualmente contra un conjunto más amplio, sin ajustar pesos mirando el periodo reservado. Luego calcular referencias móviles, validar la definición y solo posteriormente construir el modelo previo. Comprobar disponibilidad de sesiones y documentación del proveedor. No se realizó backtest, no se usaron órdenes ni se entrenó un modelo. Datos de origen excluidos del repositorio; conservarlos localmente en data/.

## Análisis anual y clasificación relativa

Después de generar `detalle.json`, ejecutar:

```bash
python resumir_anual.py --detalle outputs/2016/detalle.json --salida outputs/2016
```

Outputs: `aperturas_clasificadas.csv`, `resumen_anual.json` y `seleccion_visual.html`. Se mantienen todos los eventos en el detalle original e informe completo; la selección visual incluye únicamente casos extremos para inspección. Se calcula el percentil común frente a las últimas 60 fechas **completas y estrictamente anteriores** (180 eventos), así como el percentil dentro de cada plaza (60 eventos). La primera clase positiva requiere U_max > 0 y percentil común ≥75. Los eventos sin suficientes antecedentes o no observables quedan sin clase; no se confunden con la clase cero. No se utilizan las otras sesiones del mismo día para construir la referencia.

Para 2016 se empieza sin datos de 2015 y se respeta el calentamiento. La etiqueta es relativa al comportamiento histórico y no acredita una ganancia o señal de entrada. La interpretación de EET con `Europe/Helsinki` asume cambios estacionales EET/EEST: confirmar la convención real del proveedor y si el sello indica inicio de vela, especialmente antes de interpretar meses de verano.

### Revisión visual ciega de la frontera P75

```bash
python revisar_frontera.py --detalle outputs/2016/detalle.json --salida outputs/2016
```

Selecciona por cada sesión tres eventos a cada lado del percentil común 75, ordenados por proximidad al umbral sin repetir casos. Produce hasta 18 gráficos con escala común, sin fecha, sesión, clase, puntuación ni tramo seleccionado en `frontera_ciega.html`. Completa las valoraciones visuales y exporta el CSV de respuestas antes de abrir `frontera_resultados.html`. `frontera_casos.json` documenta las etiquetas y la cobertura de la selección. Esta es una prueba cualitativa de frontera, no una estimación representativa de rendimiento ni una prueba de rentabilidad.

### Investigación multianual 2016–2024 (reserva 2025–2026)

Usa el CSV histórico completo, pero retiene exclusivamente las velas correspondientes a las ventanas de apertura (30 min). Interrumpe la lectura al sobrepasar el último minuto solicitado y no interpreta precios del periodo reservado. La huella SHA-256 del informe se refiere al prefijo leído; la validación OHLC se limita a las ventanas retenidas. El historial relativo de 60 fechas completas es continuo durante los años; no se recalienta el modelo cada enero. No se calculan resultados de operaciones ni se entrena un modelo.

```bash
python analizar_multianual.py \
  --csv '/ruta/datos/EURUSD_BID.csv' \
  --formato eet-coma --zona Europe/Helsinki --sello inicio --lado bid \
  --inicio 2016-01-01 --fin 2024-12-31 --salida outputs/2016_2024
```

Entrega `aperturas_clasificadas.csv`, `detalle.json`, `resumen_multianual.json` y `seleccion_multianual.html`. Se evalúan por separado 2016–2019 (desarrollo) y 2020–2024 (estabilidad retrospectiva). Los años 2025–2026 quedan sin analizar. El horario EET/EEST y la semántica de la marca de tiempo siguen siendo hipótesis de interpretación de la exportación, no verificadas por el proveedor. El CSV decimal no entrecomillado puede contener representaciones ambiguas; el lector falla explícitamente si no puede identificar un único OHLC válido.

## Fase 2A: construcción de ocho características previas

Se conserva EET/EEST europeo (`Europe/Helsinki`): la comprobación en 17 reaperturas semanales de marzo, abril, octubre y noviembre de 2016 ubicó todas a las 17:00 del domingo de Nueva York; UTC+2 fijo y el ajuste estacional estadounidense discreparon en fechas de transición. Esto respalda la interpretación para 2016, sin confirmar por sí solo la semántica del sello ni todos los otros años.

```bash
python construir_preapertura.py \
  --csv '/ruta/datos/EURUSD_BID.csv' \
  --eventos outputs/2016_2024/aperturas_clasificadas.csv \
  --zona Europe/Helsinki --sello inicio --salida outputs/preapertura_2016_2024
```

Se verifican la fuente BID, la zona y el sello contra el resumen de la etapa descriptiva. El archivo se recorre en una sola pasada; se conserva una ventana de 121 velas (120 incrementos). El último minuto admisible comienza T−2 y termina en T−1. El último minuto previo T−1 se excluye. Se preservan las filas incompletas y se indica la elegibilidad, sin rellenar precios. F03 usa exclusivamente las 60 observaciones anteriores válidas de la misma sesión, y su memoria se actualiza después del corte.

Ocho características iniciales del anexo: F01 volatilidad 30 min, F03 anomalía frente a su propia sesión, F04 contracción de rango, F06 cercanía a un extremo, F10 eficiencia, F11 alternancia de signos, F12 proporción de cuerpos, F13 cambio de régimen. La lista explícita de predictores permitidos se limita a estas ocho y al identificador de sesión. El objetivo Y se incorpora para preparar el conjunto supervisado; no entra al cálculo de ninguna característica. Los valores matemáticamente indefinidos quedan vacíos; cualquier imputación posterior deberá aprenderse solo del entrenamiento. Se preserva 2025–2026 como reserva. No se entrena ni se opera.

### Cuarentena de OHLC ambiguo en preapertura

El CSV original usa comas tanto para separar columnas como para los decimales, sin comillas. Si una fila de preapertura tiene cero o varias interpretaciones OHLC válidas, el lector registra la incidencia (línea, minuto UTC, sesión, fecha de evento, número de interpretaciones) y excluye el minuto completo, sin interpolación ni elección arbitraria. Un evento cuya ventana quede incompleta no entra en la muestra común elegible. El archivo `incidencias_preapertura.csv` y el resumen permiten auditar la pérdida; la clasificación posterior existente permanece intacta. El lector descriptivo sigue deteniéndose si encuentra OHLC ambiguo.

## Fase 2B: primera comparación predictiva cronológica

El archivo `evaluar_preapertura.py` utiliza únicamente las filas elegibles y las ocho variables declaradas. Compara B0 (frecuencia histórica por sesión, suavizada), B1 (sesión, F01 y F03) y M (sesión y las ocho características). B1 y M son regresiones logísticas con penalización exacta de pérdida media (ridge/elastic net) mediante SciPy. La selección de lambda/alpha se hace en los tres años internos anteriores a cada año externo, con la regla de un error estándar; se reaprende imputación y escala dentro de cada ajuste. No se mezclan fechas ni se usa la etiqueta futura como predictor. Se retiran posibles solapamientos de ventanas inmediatas. 2016–2019 inicia el aprendizaje; se evalúa 2020–2024 de forma expansiva. 2025–2026 no se procesan.

```bash
uv run --no-project --python 3.12 --with-requirements requirements-ml.txt python evaluar_preapertura.py \
  --dataset outputs/preapertura_2016_2024/dataset_preapertura.csv \
  --salida outputs/modelos_2020_2024
```

Dependencias fijadas en `requirements-ml.txt`. Salidas: `predicciones_walkforward.csv` y `resumen_modelos.json`. Brier más bajo es mejor; AP más alta es mejor. Contraste primario B1−M en Brier, promedio equitativo de año y sesión, intervalo de incertidumbre mediante 5.000 réplicas emparejadas por fecha con bloques de longitud media 10, estratificadas por año. Un valor positivo favorece M; si el intervalo incluye cero, no se acredita una mejora. El conjunto real se procesa localmente; GitHub prueba con datos artificiales. No hay entradas, salidas ni órdenes y los resultados no miden rentabilidad.
