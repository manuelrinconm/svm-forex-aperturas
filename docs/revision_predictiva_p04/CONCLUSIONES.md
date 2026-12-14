# Dictamen científico sobre la predicción de aperturas

## Decisión de la auditoría

**Magnitud · A condicionada.** Hay fundamento para diseñar el primer contraste de predicción del desplazamiento absoluto. El entrenamiento queda pendiente de la certificación del reloj, de la disponibilidad efectiva de las velas, del registro del protocolo y de la autorización de Manuel. Ningún resultado actual mide la reducción del error de un pronóstico nuevo.

**Forma · C para la pregunta predictiva.** Mantener congeladas las dos cotas V2. Preguntar si la geometría previa aporta información adicional sobre ambas cotas frente a una referencia que ya conoce la actividad. Para estudiar simultáneamente amplitud y profundidad del retroceso, añadir como investigación secundaria la distribución conjunta de magnitud y retroceso. Esta reformulación afecta a la pregunta y al contraste, con V2 como medición original.

**Razón principal.** Al comparar actividad alta con baja en 2020–2024, las medias del desplazamiento y del retroceso superior aumentan en las 15 combinaciones de plaza y año. La cota inferior de forma aumenta en ocho y disminuye en siete. La actividad distingue escalas de movimiento y también escalas de retroceso. La calidad relativa exige una prueba propia.

La opción B exigiría fortalecer predictores antes de ensayar los actuales. Los 62 candidatos ya contienen múltiples mediciones del mismo fenómeno. La opción D exigiría evidencia de escasa utilidad conjunta con precisión suficiente, todavía ausente. La opción E exigiría un cambio sustancial sin haber agotado la medición actual, que conserva información y explicita la ambigüedad OHLC.

**Siguiente actividad · P05.0.** El equipo de datos debe documentar y contrastar la hora de origen, el significado del sello y la latencia real de publicación de la última vela. El responsable científico debe resolver cualquier discrepancia antes de construir la matriz de entrenamiento. [Hoja de ruta](HOJA_DE_RUTA.md)

## Qué se pudo verificar

**Corte de referencia.** Repositorio privado `manuelrinconm/svm-forex-aperturas`, rama `research/caracterizacion-sesiones`, commit `523ee325e1044a806504baf19b2998e593aac632`. Se revisaron documentos, código, pruebas, dictamen V2/V2.1, tablas derivadas y manifiestos. Se verificó el identificador Git de 57 archivos. Los datos de entrada de la réplica proceden de las cinco carpetas predictivas del corte.

Se contrastaron los cuatro SHA-256 de salidas P01 y P03B con ambos manifiestos y el resumen P04. Los archivos de cada fase coinciden con los objetos de los commits de origen. Se reconstruyeron de forma independiente las 7.044 claves por calendarios locales, las 14 transformaciones P03A, la normalización F03 desde F01, las identidades comprobables de V2 y las muestras utilizadas.

| Tabla comparada por claves | Filas | Diferencias sobre tolerancia |
|---|---:|---:|
| P02, asociaciones | 3.267 | 0 |
| P02, pares de redundancia | 3.168 | 0 |
| P03A, 14 transformaciones | 1.386 | 0 |
| P04, asociaciones | 12.276 | 0 |
| P04, quintiles | 1.860 | 0 |
| P04, cruce 3 × 3 | 54 | 0 |
| Total | 22.011 | 0 |

Se igualaron claves y conteos. Con tolerancia absoluta de 10⁻¹², el mayor error observado fue aproximadamente 1,24345 × 10⁻¹⁴. Se ejecutaron 41 pruebas sintéticas originales de seis módulos descriptivos, todas satisfactorias. [Réplica](EVIDENCIAS/replica.csv) · [Insumos](EVIDENCIAS/insumos.json)

**Límite de verificación.** El prefijo M1 original de 198.495.104 bytes y la tabla individual de la revisión V2 anterior no están en el árbol auditado. Su procedencia, los extremos intravela, la construcción desde filas crudas y la igualdad evento por evento con aquella revisión siguen sin certificación independiente. La coincidencia de derivados acredita consistencia interna.

## Cohortes y exclusión por calendario

La agenda incluye 2.348 días hábiles UTC y tres marcadores por día. El objetivo se observa en 7.014 aperturas. La muestra común de P04 representa 6.595 de las 7.044 previstas, un 93,6 %. El periodo 2016–2019 aporta 2.827 y el periodo 2020–2024 aporta 3.768. Ambos se han explorado.

| Plaza | Agenda | Con objetivo | Previa 60 y objetivo | P01 | P03A | P04 |
|---|---:|---:|---:|---:|---:|---:|
| Tokio | 2.348 | 2.342 | 2.341 | 2.171 | 2.111 | 2.078 |
| Londres | 2.348 | 2.336 | 2.336 | 2.336 | 2.276 | 2.256 |
| Nueva York | 2.348 | 2.336 | 2.336 | 2.335 | 2.275 | 2.261 |
| Total | 7.044 | 7.014 | 7.013 | 6.842 | 6.662 | 6.595 |

La secuencia de pérdidas es exhaustiva y depende de ese orden. Faltan 30 objetivos. Otras 172 aperturas observables carecen de 120 minutos completos. La memoria causal de 60 observaciones previas por plaza retira 180. Después se pierden 66 casos por desplazamiento previo cero y uno por F11 indefinida. Hubo 69 ceros previos en el conjunto disponible, tres ya excluidos en etapas anteriores.

**Lunes de Tokio.** Hay 470 previstos y 468 con objetivo. Cuando Tokio abre a las 19:00 dominicales de Nueva York, 161 de los 162 observables tienen 119 velas válidas y uno tiene 59. A las 20:00 los 306 observables tienen las 120. El requisito deja fuera una franja estacional completa. Los 60 minutos recuperan 161 lunes y los 30 recuperan los 162.

La ventana de 120 minutos comienza en T−121. Si el mercado reabre a las 17:00 de Nueva York y T corresponde a las 19:00, la primera vela exigida comienza a las 16:59. Es una explicación compatible con los conteos. La ubicación exacta del hueco y el horario del proveedor requieren trazas originales. [Lunes](EVIDENCIAS/lunes_tokio.csv) · [Selección](EVIDENCIAS/seleccion.csv)

## Cuánto cambia el movimiento

**Análisis exploratorio adicional.** Se conservan los terciles por plaza del rango medio de vela de los 30 minutos previos, fijados en la muestra común de 2016–2019. Las igualdades van al grupo inferior. Se comparan los extremos en 2020–2024, manteniendo separados los tres mercados. Los contrastes de este apartado son descriptivos.

| Plaza | n baja / alta | d media baja / alta | d mediana baja / alta | Diferencia media e intervalo 95 % |
|---|---:|---:|---:|---:|
| Tokio | 554 / 324 | 3,07 / 6,00 | 2,50 / 4,80 | +2,93 [2,27 a 3,68] |
| Londres | 535 / 360 | 5,92 / 11,94 | 4,60 / 9,70 | +6,02 [4,90 a 7,16] |
| Nueva York | 427 / 480 | 4,91 / 8,99 | 4,00 / 6,75 | +4,08 [3,11 a 5,17] |

Las diferencias se calculan antes de redondear. Las medias y las medianas de d son mayores en el grupo alto en las 15 comparaciones anuales. Los cambios de frecuencia entre terciles reflejan desplazamientos de la distribución, especialmente en Tokio, y desaconsejan interpretar los grupos como probabilidades fijas.

| Plaza | Variable con máximo absoluto para d | ρ agrupada | ρ intraanual | Intervalo de ρ anuales |
|---|---|---:|---:|---:|
| Tokio | Rango medio de vela 60 | 0,308 | 0,167 | 0,082 a 0,242 |
| Londres | Rango medio de vela 60 | 0,329 | 0,246 | 0,154 a 0,367 |
| Nueva York | Rango medio de vela 120 | 0,270 | 0,216 | 0,139 a 0,328 |

La ρ intraanual es la correlación entre rangos centrados y estandarizados dentro de cada año, reunidos después. El descenso en Tokio ilustra el peso de las diferencias entre años. Los máximos fueron identificados tras ver los 62 candidatos. Se requiere un contraste futuro con una referencia de actividad suficientemente competitiva. [Actividad](EVIDENCIAS/actividad.csv) · [Contrastes anuales](EVIDENCIAS/contrastes_anuales.csv)

## Qué ocurre con la forma y el retroceso

En las 7.014 aperturas observables hay 40 con d igual a cero. En 832 las dos cotas de forma difieren. El ancho medio es 0,0057, el percentil 95 es 0,0434 y el máximo es 0,3462. Este ancho recoge incertidumbre sobre el orden de precios dentro de la vela. Un intervalo predictivo futuro debe representar además la variabilidad entre aperturas.

| Plaza | Δ media de u_inf [95 %] | Δ media de u_sup [95 %] | Δ media de m_sup en pips [95 %] |
|---|---|---|---|
| Tokio | −0,014 [−0,046 a 0,018] | −0,014 [−0,047 a 0,019] | +3,73 [3,10 a 4,43] |
| Londres | +0,023 [−0,006 a 0,050] | +0,023 [−0,006 a 0,052] | +5,76 [4,88 a 6,63] |
| Nueva York | −0,013 [−0,042 a 0,016] | −0,017 [−0,046 a 0,013] | +4,93 [4,18 a 5,77] |

Δ compara actividad alta con baja. Para m se condiciona a d positivo. Los tamaños bajo/alto son 545/322, 532/359 y 426/477. Los intervalos de forma incluyen cero en las tres plazas y con los tres tamaños de bloque. En Londres el signo de u_inf es positivo en los cinco años y el contraste agrupado sigue siendo impreciso.

**Acoplamiento matemático.** La ρ entre d y u_inf dentro de plaza va de 0,867 a 0,889. Ambas incluyen d por construcción. La ρ entre d y m_sup cuando d es positivo va de 0,070 a 0,105. La relación entre dos resultados posteriores es un diagnóstico del objetivo. Usar el d realizado como predictor de la forma de esa misma apertura introduciría información futura.

**Incertidumbre.** Se usaron 5.000 remuestras circulares de fechas UTC, estratificadas por año, con índices compartidos entre plazas. Bloque central de 10 días hábiles y sensibilidades de 5 y 20. Intervalos percentiles puntuales, condicionales a los cortes iniciales fijos. No corrigen la búsqueda previa, la incertidumbre de los cortes ni los cambios de régimen. [Geometría](EVIDENCIAS/geometria.csv) · [Intervalos](EVIDENCIAS/intervalos_bloques.csv)

## Interacciones y dependencia entre plazas

Los máximos absolutos posteriores de ρ para u_inf fueron 0,0685 en Tokio, 0,0552 en Londres y 0,0614 en Nueva York. Sus variables respectivas fueron extremidad de 120 minutos, rango de 30 y extremidad de 30. Los coeficientes con signo pasaron de +0,033 a −0,068, de −0,001 a +0,055 y de −0,012 a +0,061. Una relación marginal débil puede ocultar una interacción. Por ejemplo, dos variables centradas e independientes pueden tener asociación lineal nula con su producto y determinarlo conjuntamente.

**Una interacción concreta.** Entre aperturas con actividad previa alta, la diferencia de u_inf posterior entre forma previa alta y baja fue +0,028 [−0,028 a 0,085] en Tokio, −0,047 [−0,099 a 0,006] en Londres y −0,002 [−0,051 a 0,047] en Nueva York. Los intervalos son exploratorios. La tabla de 62 variables añade el contraste entre extremos agrupados y centro de los quintiles. En Londres para forma previa inferior pasa de −0,032 a +0,050. Un contraste aislado es sensible al periodo.

| Actividad de origen y magnitud de destino | ρ 2016–19 | ρ 2020–24 | ρ intraestrato 2020–24 |
|---|---:|---:|---:|
| Tokio a Londres | 0,193 | 0,247 | 0,091 |
| Tokio a Nueva York | 0,149 | 0,171 | 0,034 |
| Londres a Nueva York | 0,187 | 0,224 | 0,084 |

Se emparejó la actividad de los 30 minutos previos de una plaza ya iniciada con la apertura posterior del mismo día UTC. La última columna calcula rangos estandarizados dentro de año y tercil de actividad local. Queda asociación de magnitud más pequeña. Para u_inf, los coeficientes estratificados posteriores son 0,023, 0,001 y 0,014. Estratificar de este modo deja variación residual de actividad y otras causas comunes. La información incremental requiere comparar pronósticos emparejados. [Contexto](EVIDENCIAS/contexto_plazas.csv) · [62 variables](EVIDENCIAS/diagnostico_62.csv)
