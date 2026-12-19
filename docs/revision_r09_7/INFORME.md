# ¿Qué puede anticiparse antes de abrir una fase del EUR/USD?

> **Aclaración verificada** · [Adversidad desde el precio de entrada](DEFINICION_ADVERSIDAD.md). Se confirma la compatibilidad de V3.1 y los estudios recientes de primer alcance; los retrocesos internos favorables no penalizan Q. Las fórmulas anteriores se identifican por separado. No cambian los resultados de este informe.

**Auditoría científica integral hasta R09.7 · 19 de diciembre de 2026 · Revisión terminada con limitaciones**

[Anexo con las 26 filas de desarrollo y los contrastes](EVIDENCIA.md) · [Código de la auditoría](evidencia/auditar.py) · [Resultados numéricos](evidencia/resultados.txt)

Ámbito de la revisión solicitada para Astra. Este dictamen documenta las comprobaciones de esta continuación. Las evaluaciones históricas, los cálculos nuevos y las propuestas se identifican por separado. El cierre se refiere a la revisión y deja abierta la validación predictiva.

## 1. Resumen ejecutivo científico

**La señal más defendible anticipa la escala del movimiento.** En cinco pruebas anuales de desarrollo, la mediana por fase y duración erró en promedio 12,32 pips. Al añadir ATR y mediana reciente, un modelo lineal en logaritmos bajó a 9,99. El promedio de siete modelos alcanzó 9,55. La mayor reducción observada se obtiene al medir cuánta actividad trae el mercado. Las diferencias entre los mejores modelos son mucho menores.

**La pregunta original exige también el orden del recorrido.** En otro conjunto común de 6.185 fases medí si el precio llegó a un objetivo conocido antes de abrir sin exceder en contra el 20 % de esa distancia. Hubo 852 éxitos seguros y uno adicional posible. Una referencia que solo pronostica el alcance y aplica la proporción histórica de recorridos limpios obtuvo mejor puntuación de Brier que los dos intentos de individualizar la limpieza. La evidencia de un componente adverso predecible por separado sigue siendo insuficiente.

**R09.7 no acredita una arquitectura ganadora.** En las 1.301 fases de 2024 el ensamble híbrido tuvo el menor MAE y un Transformer tuvo el menor RMSE. El intervalo de diferencia de MAE entre los dos ensambles incluye cero. Se reutilizó ese año para muchas comparaciones y faltan réplicas por semilla.

**Decisión recomendada.** Cerrar la búsqueda abierta de arquitecturas por ahora. Probar si el historial de cruces de la apertura y la forma del precio aportan información sobre la adversidad una vez estimada la magnitud. Mantener V3.1 como etiqueta descriptiva original. R08 ya evaluó 2025–2026 y obliga a reservar observaciones realmente posteriores para una confirmación nueva.

## 2. Estado actual de la investigación

### Tres preguntas y tres relojes

| Pregunta | Información disponible al emitir el pronóstico | Resultado observado al terminar la fase |
|---|---|---|
| ¿Cuánto rango tendrá? | Contexto cerrado hasta la apertura | Amplitud total R, con extremos en cualquier orden |
| ¿Cuánto podrá separarse de la entrada? | Igual información y referencias históricas | Excursiones U y D, dominante F y su percentil M |
| ¿Llegará suficientemente lejos antes de sufrir un adverso? | Igual información y distancia T ya calculable | Primer alcance limpio a uno u otro lado, o ninguno |

Las tres preguntas utilizan la **fase completa**, desde su apertura hasta su fin. Un traslape tiene apertura, extremos e historial propios. Las cinco fases disjuntas son Tokio (TK, 420 o 480 min), Tokio–Londres (TK+LD, 60 o 120), Londres (LD, 180 o 240), Londres–Nueva York (LD+NY, 240 o 300) y Nueva York (NY, 240 o 300). Las distintas duraciones responden al calendario. Predicción en apertura implica calcular con información cerrada. El precio de apertura sirve de origen para medir las etiquetas.

### Evidencia acumulada

| Etapa | Qué se aprendió | Qué queda abierto |
|---|---|---|
| V3.1 y XGBoost | Se consolidó la calificación. Para Q ≥ 60, AP media anual de 0,3122 con contexto corto y 0,3197, 0,3195 y 0,3153 al añadir una, dos y tres fases. Ocho variables adicionales sin ganancia clara. | La calidad mezcla magnitud y adversidad. |
| Descomposición V3.1 | En los informes originales, Ridge para F pasó de 10,7793 a 9,3249 pips de MAE medio anual. M y el veto de adversidad se pueden estudiar por separado. | Medir qué explica el desempeño conjunto. |
| R01–R04 | Comparaciones de aperturas, velas maestras y rupturas. R02 informó MAE de 8,912 pips tras ruptura M5. R03 exploró volatilidad realizada y percentiles. En R04, 347 de 6.277 rupturas M5 llegaron a 40 pips, 230 con adversidad de hasta 20 % y siete sin adversidad. | Cambian el momento de emisión, los horizontes y las poblaciones. Esos números no ordenan los modelos de apertura. |
| R05–R07 | Amplitud a la apertura, alternativas de características y modelos, predicciones por fase disponibles. | Distinguir la señal de escala de la utilidad de cada representación. |
| R08 | Prueba temporal ya realizada con 2025 y parte de 2026. | Mantener el resultado como antecedente de aquel protocolo. |
| R09.1–R09.7 | Tensores, redes recurrentes y convolucionales, híbridos, varias escalas y atención. Comparaciones de desarrollo en 2024. | Faltan predicciones neuronales individuales, múltiples semillas y una evaluación posterior sin selección. |

El estado anterior de esta rama llegaba en su portada a L11.6. Esta revisión reúne también los experimentos posteriores aportados en paquetes y registros locales. El [anexo](EVIDENCIA.md) identifica qué se pudo reproducir.

## 3. Auditoría metodológica

### 3.1 Reconstrucción de fases y etiquetas

Se leyeron de nuevo los nueve años M1 BID, comprobando identidad de los ficheros anuales, filas en cuarentena, precios enteros en décimas de pip, orden y consistencia OHLC. De 3.367.377 filas, 138 quedaron en cuarentena y 3.367.239 fueron utilizables. Se verificaron límites del calendario entregado, conteos y ausencia de superposición. La convención del laboratorio, hora de inicio con zona Europe/Helsinki convertida a UTC, sigue pendiente de confirmación documental del proveedor. La coincidencia interna no resuelve esa cuestión.

| Universo 2016–2024 | Fases | Motivo del cambio de denominador |
|---|---:|---|
| Programadas | 11.740 | Incluye huecos |
| Completas | 11.637 | 54 sin filas y 49 incompletas |
| Elegibles para amplitud | 11.237 | Ancla ATR y al menos 40 antecedentes comparables |
| Completas con lado dominante | 11.612 | Se apartan 25 empates solo para la línea V3.1 |
| Con dominancia y 252 antecedentes | 9.297 | Otras 2.315 carecen de historial suficiente |
| Con contexto común de las etapas predictivas V3.1 | 9.204 | 93 sin el contexto común exigido |
| Evaluación histórica de amplitud / diagnóstico V3.1 | 6.449 / 6.185 | Solo 2020–2024, con sus respectivas reglas |

A partir de la apertura O, el máximo H y el mínimo L, en unidades de pips, **U = H − O**, **D = O − L**, **R = U + D** y **F = máximo(U,D)**. Por ejemplo, U = 25 y D = 20 dan 45 pips de amplitud y solo 25 desde la apertura en el mejor lado. El cierre no sustituye los extremos. El lado que maximiza F se conoce retrospectivamente.

- **R05–R09.** El evento alto en amplitud significa R igual o superior al cuantil empírico 0,80 de las últimas 40 a 252 fases completas del mismo tipo y duración. El valor se calcula antes de incorporar la observación actual. La puntuación para ordenar es R pronosticado dividido por ese umbral.
- **V3.1.** Para F se usan exactamente 252 fases dominantes previas del mismo tipo y duración. Si b es el número de recorridos menores y e el de empates, M = 100 × (b + 0,5e + 0,5) / 253. Este percentil y el P80 de R corresponden a variables distintas.
- **Adversidad.** Se orienta el precio según el lado dominante. Solo cuenta la distancia al otro lado de la apertura. Se toma el máximo adverso antes del primer extremo F y, por separado, después de alcanzarlo. Se dividen ambos por F para obtener a_pre y a_post. Una caída de +40 a +5 pips aporta cero adversidad si la apertura queda intacta.
- **Calificación preservada.** Con las cotas superiores conservadoras, a_pre > 0,20 veta la fase. El 10 % se conserva como referencia de alta calidad. Si pasa el veto, Q = M / (1 + a_pre + 0,25 a_post). Una fase buena requiere **Q ≥ 60 puntos**. El umbral de 60 puntos se introdujo en la etapa de clasificación posterior a la definición de Q. Se aplica directamente a la nota. No se añade penalización por el cierre o por ruido interno. El adverso posterior pesa una cuarta parte del previo.
- **Reproducción.** De las 9.297 con historial, 4.736 pasaron el veto y 4.561 quedaron negativas por adversidad. Hubo 2.141 buenas. Empates, huecos y casos sin historia quedan aparte. La ambigüedad del minuto del máximo cambió las cotas previas en cinco casos y las posteriores en seis, con dos comunes. Ninguno cambió la decisión del veto ni del corte de 60.

### 3.2 Integridad de las variables y el tiempo

Se reprodujeron 11.636 anclas disponibles con ATR14 M15 de Wilder y reinicio tras discontinuidades. Se contrastaron el origen temporal de cinco campos de R05 y once de R06, la alineación de las matrices de 11 y 122 variables, la identidad de las fases previas y las fronteras de los tensores. Los extremos y el cierre derivados de las cuatro escalas coincidieron con las fases M1. Ningún final de fuente comprobado excedió la apertura respectiva. Este control no reconstruye una por una las 122 transformaciones ni acredita el instante de llegada de una cotización en vivo.

| Escala | Velas cerradas | Longitud por fase | Ausencia entre 11 indicadores | Ausencia de ATR14 |
|---|---:|---:|---:|---:|
| M5 | 596.292 | 12–96 | 0,62 % | 0,01 % |
| M15 | 198.764 | 4–32 | 4,95 % | 0,65 % |
| M30 | 99.382 | 2–16 | 11,70 % | 3,89 % |
| H1 | 49.691 | 1–8 | 25,39 % | 10,29 % |

C122 reúne 102 variables compactas, incluidas las de calendario y contexto, ATR a varias escalas, relaciones, antecedentes y referencias históricas, más 20 de la misma fase. El contexto básico de 11 está incluido en C122. El 1,63 % de las celdas C122 está ausente. En 480 de 11.237 aperturas se arrastró un ancla anterior, de hasta 4.440 minutos de antigüedad. En 36 casos la fase completa precedente saltó posiciones programadas. La memoria de algunos estimadores de R06 tras un hueco difiere del reinicio de los indicadores de los tensores. Conviene separar los efectos de escala, reinicio y máscara.

Las secuencias tienen 28 canales que representan precios relativos, morfología, indicadores de volatilidad y bandas, identidad y progreso de fase. Las máscaras de ausencia duplican a 56 canales y a 22 o 244 entradas estáticas. Se revisó el ajuste de normalización con entrenamiento, el relleno de ausencias a cero estandarizado, el recorte a ±10 y el tratamiento del relleno temporal. El reajuste incorpora 2023 solo al terminar la selección. R07 usa tratamiento de ausencias propio de cada familia o imputación y escalado aprendidos en el pasado.

### 3.3 Qué periodos se pueden comparar

| Diseño | Ajuste y selección | Evaluación y condición |
|---|---|---|
| R07 y controles simples | Ventana expansiva. Para 2020 se ajusta hasta 2019 y se añade un año por pliegue. | 2020–2024, desarrollo histórico. La elección de familias ya utilizó conocimiento de estos años. |
| Diagnóstico común V3.1 | Misma separación anual, solo antecedentes con historia y contexto. | 2020–2024, exploratorio. No se eligió el lado futuro para emitir el pronóstico. |
| R09 | 8.644 fases de 2016–2022, selección de época con 1.292 de 2023, reajuste sobre 9.936. | 1.301 de 2024, año repetidamente consultado. |
| R08 | Un ajuste con 11.237 fases hasta 2024. | 2025 hasta el 7 de diciembre de 2026 UTC, ya examinado. |

Las fases objetivo no se solapan, pero las historias móviles se comparten. Es válido incorporar una fase cerrada a la siguiente predicción si se respeta el momento de disponibilidad. Para inferencia deben conservarse las dependencias. En los cálculos nuevos se emparejaron pérdidas por fase y se remuestrearon bloques circulares de cuatro semanas contiguas dentro de cada año, 5.000 réplicas, con sensibilidad de una y ocho semanas para MAE. Son intervalos percentiles nominales del 95 % condicionados a pronósticos ya ajustados, sin incluir nueva selección ni incertidumbre por semillas [4, 9–11].

## 4. Evaluación crítica de los resultados

### 4.1 Amplitud total a la apertura

**Recalculado.** Se comprobaron las 84 filas de métricas de R07 desde sus pronósticos por fase, las siete medidas de cada fila y el promedio de los siete componentes. Se añadieron dos controles. CAL estima la mediana histórica de entrenamiento por fase y duración. LOG ajusta por mínimos cuadrados el logaritmo de R con intercepto de cada grupo, logaritmo del ATR14 y logaritmo de la mediana móvil. Recupera pips por exponenciación, sin corrección para la media. BASE_ATR multiplica el ATR disponible por la mediana histórica de R/ATR en fases comparables.

| Modelo, 6.449 fases | MAE ↓ | RMSE ↓ | R² ↑ | AUC P80 ↑ | AP P80 ↑ | Error ≤10 pips | Sesgo |
|---|---:|---:|---:|---:|---:|---:|---:|
| CAL | 12,325 | 19,533 | 0,096 | 0,553 | 0,242 | 58,09 % | −4,22 |
| BASE_ATR | 10,000 | 16,426 | 0,361 | 0,791 | 0,567 | 67,86 % | −2,86 |
| LOG | 9,987 | 16,636 | 0,344 | 0,786 | 0,561 | 68,74 % | −3,59 |
| XGB R06, 102 variables | 9,663 | 16,304 | 0,370 | 0,806 | 0,590 | 70,43 % | −4,00 |
| XGB C122 | 9,610 | 16,122 | 0,384 | 0,806 | 0,590 | 70,49 % | −3,57 |
| CatBoost | 9,571 | 16,097 | 0,386 | 0,807 | 0,593 | 70,35 % | −3,67 |
| ENS_media | **9,551** | 15,818 | 0,407 | 0,809 | 0,592 | 70,20 % | −2,74 |

MAE es el error absoluto medio y RMSE da mayor peso a errores grandes. Ambos y el sesgo se expresan en pips. El sesgo es pronóstico menos observado. R² compara el error cuadrático con la variación alrededor de la media observada en evaluación. Random Forest tuvo RMSE 15,538 y R² 0,428 en R07, con MAE 9,958. Cambiar la pérdida cambia el orden [5]. La media simple combina XGBoost C122, LightGBM, CatBoost, Random Forest, ElasticNet, SVR y un HAR adaptado.

| Diferencia de MAE, primero menos segundo | Pips | IC 95 % nominal, bloques de cuatro semanas |
|---|---:|---:|
| LOG − CAL | −2,338 | [−2,990, −1,776] |
| ENS_media − BASE_ATR | −0,449 | [−0,538, −0,359] |
| ENS_media − LOG | −0,436 | [−0,606, −0,304] |
| XGB C122 − XGB R06 | −0,053 | [−0,097, −0,009] |
| ENS_media − CatBoost | −0,020 | [−0,058, +0,020] |

La ganancia del promedio respecto al ATR es **4,49 %**. Los extremos del intervalo permanecen negativos con bloques de una u ocho semanas. La comparación con CatBoost es incierta. El pequeño beneficio observado al añadir 20 variables a XGBoost debe interpretarse teniendo en cuenta cuántas familias se exploraron.

| Año | n | R alta | MAE ATR | MAE LOG | MAE promedio de siete | AUC del promedio | AP del promedio |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 1.299 | 34,57 % | 10,73 | 11,24 | 10,37 | 0,787 | 0,700 |
| 2021 | 1.300 | 10,77 % | 7,97 | 7,95 | 7,65 | 0,736 | 0,263 |
| 2022 | 1.257 | 42,16 % | 13,18 | 12,95 | 12,54 | 0,721 | 0,665 |
| 2023 | 1.292 | 9,75 % | 9,96 | 9,73 | 9,44 | 0,678 | 0,227 |
| 2024 | 1.301 | 11,30 % | 8,26 | 8,16 | 7,85 | 0,740 | 0,374 |

- **Consistencia.** Mejora sobre ATR en los cinco años, en 22 de 25 combinaciones año–fase y en los tres terciles de ATR definidos con el pasado de cada tipo y duración. Perdió en NY de 2020 y 2021 y en LD de 2024. La reducción agregada fue de 0,99 pips en TK y apenas 0,05 en NY. LD+NY conservó el MAE más alto, 15,42 pips. En los terciles bajo, medio y alto el promedio obtuvo MAE de 7,74, 8,98 y 12,35 frente a 8,03, 9,23 y 13,19. Los terciles aproximan actividad, sin identificar por sí solos cambios estructurales.
- **Extremos.** Hay 1.392 rangos altos. La AUC conjunta de 0,809 baja a 0,732 al promediar las AUC anuales. Entre 25 grupos año–fase da 0,742 frente a 0,717 del ATR. Sigue habiendo señal dentro de grupos. Parte de la aparente facilidad global viene de comparar contextos muy distintos. Un umbral histórico no fija la prevalencia futura en 20 %. La AP anual media es 0,446 frente a 0,592 en el conjunto, con sensibilidad a la prevalencia [8].
- **Magnitud del error.** En las fases que resultaron altas, el promedio subestimó en 20,07 pips y su MAE fue 21,29. En el resto sobreestimó en 2,03 y el MAE fue 6,32. Es una selección por resultado observado. Sumar 20 pips al pronóstico trasladaría un dato futuro al ajuste.
- **Clasificación.** El clasificador directo de R05 dio AUC/AP de 0,776/0,531 frente a 0,801/0,579 del cociente de regresión comparable. Un cociente ordena, pero convertirlo en probabilidad exige calibración fuera de muestra. La AUC no indica porcentaje de aciertos.

### 4.2 Comparación controlada de los objetivos

**Nuevo cálculo.** Para separar dificultad del objetivo y diferencias entre bases de datos, se ajustó la misma regresión logística estandarizada con 62 variables previas y cinco cortes anuales. Se preservó el diseño LINEAL_p1, con calendario, últimos 30 minutos, fase anterior completa e historial. Las probabilidades para magnitud y veto coinciden con las archivadas hasta una diferencia máxima inferior a 5,1 × 10⁻¹¹. Dirección, cruce posterior y primer alcance se calcularon como diagnósticos adicionales. Referencia de cada evento = frecuencia acumulada en la misma fase de entrenamiento.

| Evento en 6.185 fases comunes | Positivos | AUC anual media | AP anual media | Brier modelo ↓ | Brier referencia | Δ Brier e IC 95 % |
|---|---:|---:|---:|---:|---:|---|
| Desplazamiento M ≥ 80 | 1.281 | 0,673 | 0,367 | 0,1405 | 0,1691 | −0,0286 [−0,0383, −0,0208] |
| Buena V3.1 | 1.495 | 0,600 | 0,326 | 0,1744 | 0,1857 | −0,0113 [−0,0145, −0,0083] |
| Adversidad previa ≤20 % de F | 3.161 | 0,518 | 0,530 | 0,2522 | 0,2501 | +0,0020 [+0,0006, +0,0035] |
| Lado dominante alcista | 3.107 | 0,523 | 0,519 | 0,2513 | 0,2498 | +0,0015 [+0,0002, +0,0027] |
| Cruza en contra después de F | 1.914 | 0,505 | 0,314 | 0,2164 | 0,2141 | +0,0023 [+0,0013, +0,0032] |
| Alcanza T limpiamente por algún lado | 852 | 0,620 | 0,216 | 0,1138 | 0,1202 | −0,0064 [−0,0086, −0,0042] |

La AUC y la AP ponderan cada año por igual. Brier es el promedio por observación de (probabilidad − resultado binario)². Un Δ negativo favorece al modelo. Se compara cada fila con su propia referencia porque las prevalencias cambian. La ventaja en Q puede provenir de su componente de magnitud. Un ordenamiento algo superior al azar para el lado dominante coexistió con un Brier peor que la frecuencia histórica. Estos resultados se limitan a la especificación probada.

### 4.3 Volver a la pregunta de la entrada

**Diagnóstico exploratorio de la auditoría.** Se eligió como objetivo T la primera décima de pip que habría alcanzado M ≥ 80 según las 252 observaciones previas comparables. Se conoce la distancia en la apertura. Esta elección facilita contrastar la pregunta con V3.1 y no modifica su fórmula ni impone 40 pips. El mismo nivel relativo se evalúa hacia arriba y hacia abajo.

Se recorren las velas M1 en orden hasta la primera llegada a T de cada lado. El intento de ese lado falla al exceder en contra 0,20 × T medido desde la entrada. La igualdad se permite. Los retrocesos que respetan la apertura se ignoran. Si la primera llegada y la superación adversa caen dentro de la misma vela y su apertura no resuelve el orden, se conserva una cota segura y otra posible. M1 distingue minutos diferentes, pero en general no identifica el orden intraminuto.

| Año | Fases | Alcanzaron T | Alcance limpio seguro |
|---|---:|---:|---:|
| 2020 | 1.246 | 397 | 257 |
| 2021 | 1.266 | 158 | 122 |
| 2022 | 1.170 | 442 | 259 |
| 2023 | 1.250 | 129 | 93 |
| 2024 | 1.253 | 155 | 121 |
| **Total** | **6.185** | **1.281** | **852** |

La mediana del objetivo histórico fue 30,3 pips en TK, 26,0 en TK+LD, 32,8 en LD, 48,4 en LD+NY y 26,6 en NY. Son distancias objetivo, distintas del recorrido medio observado. Alcanzó T un 20,71 % de fases. El alcance limpio seguro representó **13,78 % del total** y **66,51 % de los alcances**. Hubo 412 al alza, 440 a la baja y un caso adicional de orden incierto. En 58 se confirmó adversidad exactamente cero hasta T.

| Cruce de etiquetas observadas | Limpio seguro | Sin limpieza confirmada | Total |
|---|---:|---:|---:|
| Buena V3.1 | 840 | 655 | 1.495 |
| Resto con etiqueta | 12 | 4.678 | 4.690 |
| Total | 852 | 5.333 | 6.185 |

De las 1.495 buenas, 529 nunca llegaron a T y 126 llegaron sin limpieza segura. Las otras 840 representan **56,19 %** de las buenas. Visto al revés, **98,59 %** de los recorridos limpios tienen buena nota. Estas proporciones comparan etiquetas conocidas al cierre y no representan precisión de un pronóstico.

En los 12 limpios sin buena nota, el veto de V3.1 opera antes de llegar al extremo final. Ejemplo ilustrativo en minutos sucesivos, con T de 30 pips y trayectoria desde cero a +30, luego −9 y después +40. El primer alcance ya fue limpio. Al evaluar el extremo de 40, el adverso previo es 9/40 = 22,5 % y activa el veto. Las dos mediciones contestan preguntas distintas.

### 4.4 ¿Se anticipa la limpieza más allá de la magnitud?

Llamemos H al evento de tocar T por cualquier lado y C al de lograrlo limpiamente. Como C implica H, **P(C | X) = P(H | X) × P(C | H, X)**. H aquí es el evento de alcance, distinto del máximo de precio de la sección 3. Se mantuvo fijo el estimador de alcance. Cada año se ajustó la segunda parte solo con alcances de años anteriores, de 465 a 1.591 casos según pliegue. Se pronosticaron todas las fases del año de prueba, sin filtrar por su alcance futuro.

| Pronóstico de C | AUC anual media | AP anual media | Brier global | Probabilidad media |
|---|---:|---:|---:|---:|
| Probabilidad de alcance × fracción limpia histórica entre alcances | **0,6304** | **0,2294** | **0,112954** | 14,25 % |
| Probabilidad de alcance × logística condicional | 0,6191 | 0,2228 | 0,113504 | 13,85 % |
| Logística directa del evento limpio | 0,6199 | 0,2164 | 0,113806 | 14,03 % |

Frente al producto simple, el modelo condicional cambió Brier en **+0,000551** [−0,000692, +0,001686] y el directo en +0,000853 [+0,000083, +0,001654]. El segundo intervalo es nominal, tras varios análisis. Entre los 1.281 alcances ya realizados, la logística condicional obtuvo AUC media 0,545 y Δ Brier de −0,00170 [−0,01091, +0,00673] frente a la frecuencia histórica. Esta última selección solo sirve de diagnóstico.

La regresión de alcance ordenó razonablemente el evento conjunto, pero dentro de los alcances observados su AUC para limpieza fue 0,431. Condicionar en un resultado cambia la población y puede introducir asociaciones de selección. Tampoco basta que la probabilidad media coincida con la frecuencia total para demostrar calibración.

Los modelos separados de alcance limpio alcista y bajista tuvieron AUC de 0,614 y 0,605. Las probabilidades sumaron más de uno en tres casos. Entre los recorridos que efectivamente fueron limpios, la razón alcista sobre la suma tuvo AUC 0,540 para distinguir el lado. Conviene imponer coherencia y separar posibilidad de evento y dirección.

### 4.5 Qué significa el antecedente R08

**Documentado en el informe ya existente.** El promedio de siete modelos obtuvo 9,4619 pips de MAE frente a 9,7429 del ATR, diferencia reportada de −0,2809 [−0,4392, −0,1392], con ocho bloques trimestrales y 2.504 fases completas de 2.520. La AUC agregada fue 0,8027. El 69,69 % de errores dentro de diez pips quedó por debajo del 70 % predefinido. Hubo deterioro ante ATR en LD y TK+LD. La lectura es favorable a una reducción modesta de MAE, con heterogeneidad y cumplimiento parcial del protocolo. No se recalcularon esas etiquetas ni se usaron estos resultados para seleccionar componentes de R09.

## 5. Matriz comparativa de arquitecturas

**Registro de Ubuntu, desarrollo 2024.** Las referencias tabulares se contrastaron con R07. Las medidas neuronales proceden de los registros de ejecución, sin réplicas independientes de entrenamiento. Se muestran representantes. El anexo incluye todas las filas finales y sus intervalos disponibles.

| Modelo | Entrada | MAE | RMSE | R² | AUC | AP | Sesgo |
|---|---|---:|---:|---:|---:|---:|---:|
| XGB C122 | Tabular | 7,9303 | 14,1781 | 0,273 | 0,731 | 0,361 | −2,80 |
| CatBoost | Tabular | 7,8815 | 14,1221 | 0,279 | 0,731 | 0,361 | −2,82 |
| ENS_media | Siete modelos R07 | 7,8544 | 13,8680 | 0,304 | 0,740 | 0,374 | −2,00 |
| MLP_C122 | Tabular | 7,8337 | 13,9997 | 0,291 | 0,756 | 0,373 | −2,71 |
| LSTM k1 | M15 | 7,8181 | 13,8970 | 0,301 | 0,746 | 0,357 | −2,56 |
| GRU | M15 | 7,8243 | 13,9266 | 0,298 | 0,743 | 0,372 | −2,52 |
| TCN | M15 | 7,9167 | 13,8086 | 0,310 | 0,745 | 0,373 | −1,48 |
| GRU_H | M15 + C122 | 7,8191 | 14,0839 | 0,282 | **0,763** | 0,369 | −3,50 |
| GRU tres escalas | M15, M30, H1 | 7,7754 | 13,9118 | 0,300 | 0,761 | **0,389** | −2,90 |
| ENS_temporal | LSTM, GRU, TCN | 7,7691 | 13,8133 | 0,310 | 0,748 | 0,379 | −2,19 |
| ENS_hibrido | Tres híbridos M15 | **7,7540** | 13,9667 | 0,294 | 0,761 | 0,374 | −3,06 |
| TR_M15 | M15 | 7,8620 | 13,7832 | 0,313 | 0,745 | 0,369 | −1,88 |
| TR_M15_C122 | M15 + C122 | 7,9263 | **13,6384** | **0,327** | 0,758 | 0,375 | **−1,01** |
| TR_MULTI | M15, M30, H1 | 7,9334 | 13,8357 | 0,308 | 0,738 | 0,368 | −1,59 |
| TR_MULTI_C122 | Tres escalas + C122 | 7,8582 | 13,8022 | 0,311 | 0,752 | 0,361 | −1,76 |
| ENS_transformer | Cuatro variantes | 7,8309 | 13,7101 | 0,320 | 0,752 | 0,374 | −1,56 |

La mejor cobertura a ±10 pips fue la del MLP C122, 79,09 %. En 2024 solo 147 de 1.301 rangos fueron altos. El resultado AP es especialmente sensible a esas observaciones.

- **Historia.** LSTM con una, dos y tres fases obtuvo MAE de 7,8181, 7,8162 y 7,8198. Añadir dos fases triplica aproximadamente la longitud procesada sin una mejora sostenida. Una fase completa es el punto de partida económico.
- **Híbridos.** El promedio híbrido frente al MLP C122 dio −0,0797 pips [−0,1600, −0,0019], frente a ENS_media −0,1005 [−0,2181, +0,0143] y frente al promedio temporal −0,0151 [−0,1337, +0,0981]. El primer contraste nominal mezcla secuencias, capacidad y el promedio de tres ajustes.
- **Escalas.** GRU de tres escalas frente a GRU M15 dio −0,0489 [−0,1327, +0,0336]. M5 solo obtuvo 8,0105. GRU_MULTI incluye M5 y Transformer multitemporal usa M15, M30 y H1. C122 puede aportar resúmenes M5 aunque la secuencia M5 esté ausente. Se necesita igualar las entradas antes de atribuir efectos a una arquitectura.
- **Atención.** El promedio Transformer frente al híbrido dio +0,0769 [−0,0464, +0,2020]. En 12 de 13 comparaciones R09.7 el intervalo incluye cero. La restante desfavorece a TR_MULTI frente a la GRU de las mismas escalas, +0,1580 [+0,0347, +0,2855]. Se remuestrearon 53 semanas, 2.000 réplicas sin corrección por selección. No hay prueba de superioridad ni de equivalencia.

La red compacta usa proyección compartida, dimensión 32, cuatro cabezas, una capa, bloque interno de 64 y dropout de 0,1. El token de resumen CLS agrega las entradas previas cerradas con atención bidireccional y máscara de relleno. En una sola capa CLS recibe los valores de entrada, sin otra capa que incorpore al resumen las interacciones ya contextualizadas entre pares de velas. Los pesos de atención por sí solos no identifican causalidad. La variante híbrida también ensancha la rama estática, de modo que cambia la capacidad. Hay 13.777 o 21.505 parámetros frente a 9.809 en la GRU y 13.393 en la TCN básicas.

El entrenamiento Transformer registrado usó CPU, dos hilos, semilla 67, AdamW, tasa 0,001, decaimiento 0,0001, lotes de 64, máximo 30 épocas y paciencia 8. Minimizar el error absoluto de R/ATR equivale a ponderar cada error en pips por 1/ATR. La selección en pips usa una pérdida diferente. Antes de añadir profundidad conviene comprobar directamente esa ponderación.

## 6. Hallazgos confirmados y preliminares

**Comprobaciones firmes en los archivos disponibles.** La aritmética de V3.1, la paridad de las etiquetas de amplitud y el promedio tabular son reproducibles sobre las fases auditadas. La distancia al primer objetivo y la distancia al extremo final separan casos reales. La muestra de 2025–2026 ya fue evaluada en R08. La capacidad de reproducir una etiqueta no certifica que esa etiqueta represente todos los atributos deseados.

**Evidencia histórica defendible.** Las variables disponibles al abrir mejoraron la medición de la escala sobre controles de calendario. El margen residual frente a ATR es más pequeño y heterogéneo. La persistencia de la actividad es una interpretación compatible con estos resultados [1–3]. No se identificó un mecanismo causal.

**Evidencia preliminar.** Hay capacidad de ordenar fases de magnitud alta, buenas V3.1 y eventos de primer alcance limpio frente a sus respectivas frecuencias. Falta demostrar que el algoritmo identifica el componente específico de poca adversidad. No se dispone de evidencia sólida de dirección por adelantado.

**Rendimientos decrecientes.** R05 comparó P3 con objetivo normalizado común. El MAE pasó de 9,8838 a 9,7744 con ATR, 9,8907 con Bollinger, 9,9048 con Keltner, 9,8572 con Donchian y 9,8687 con volatilidad realizada. Con todos los indicadores, una, dos y tres fases dieron 9,7765, 9,7839 y 9,7887. R06 obtuvo 9,6632 con cocientes y aceleración de ATR frente a 9,6581 con el bloque multiescala completo. La diferencia de 0,0051 [−0,0111, +0,0243] es pequeña e incierta. En R09.7 la selección de las cuatro variantes consumió unos 536 segundos de tiempo transcurrido en el equipo con CPU, sin contar reajustes. El historial disponible no permite una comparación controlada del coste total entre todas las familias.

## 7. Limitaciones y amenazas a la validez

| Amenaza | Estado y efecto posible | Control requerido |
|---|---|---|
| Reloj, calidad y disponibilidad | El día, el horario estacional o una etiqueta de fin de vela mal interpretada desplazarían observaciones. BID M1 no permite resolver todos los empates. | Confirmación del proveedor. Contrastar marcas con ticks independientes en semanas de cambio horario. Revisar cotas y sensibilidad con una vela de retraso. |
| Fuga dentro de variables | No se halló un final futuro en los campos examinados. Una marca temporal correcta puede coexistir con una transformación contaminada. | Regenerar cada variable con el prefijo disponible y con el futuro sustituido. Exigir igualdad y registrar el último dato real usado. |
| Cobertura retrospectiva | Saber que la fase estará completa o que no empatará utiliza el futuro. En la comparación común solo entran casos retrospectivamente evaluables. | Emitir para toda fase programada con contexto disponible. Registrar por separado resultados indeterminados, fallos y huecos. Incluir empates para objetivos simétricos en una población secundaria explícita. |
| Normalización y ausencias | La antigüedad, las máscaras o la longitud pueden revelar fin de semana, horario o interrupciones. | Comparar solo calendario, solo máscaras y antigüedad, y precios con y sin esas señales. Ajustar transformaciones únicamente con el pasado. |
| Dependencia temporal | Mismas semanas, anclas e historias de 252 observaciones. Las fases de un día comparten perturbaciones. | Cortes temporales anidados, purga de etiquetas no terminadas, bloques de calendario y sensibilidad a longitud. Nunca barajar filas entre entrenamiento y prueba. |
| Selección adaptativa | 2020–2024 influyó en las definiciones. En R09 se inspeccionó 2024 tras numerosos intentos. Se contabilizan 37 contrastes solo en los tres últimos registros. | Conservar todos los intentos y escoger una comparación primaria antes de observar datos nuevos. Ajuste de Holm para secundarios predefinidos. Si se compara una biblioteca completa, aplicar un contraste de superioridad predictiva con dependencia [10, 11]. |
| Incertidumbre del ajuste | Las redes carecen aquí de predicciones por fila y réplicas. Los intervalos disponibles omiten variación de semillas y del proceso de elección. | Guardar pesos, escaladores, versiones, semillas y pronósticos por fila. Repetir con cinco semillas fijas por modelo estocástico y agregar antes de inferir. |
| Desbalance y cambios de mercado | El evento limpio se presenta en el 13,78 % y solo 58 casos aseguran adversidad cero. Las frecuencias cambian de año a año. | Separar prevalencia, AP, calibración, error por fase y por régimen. Evitar optimizar la clase de 58 casos o ajustar el umbral en el año de prueba. |
| Ausencia de confirmación nueva | El protocolo y las huellas de R08 son evidencia documental. No acreditan por sí mismos un sello temporal externo. | Crear nueva reserva cronológica y registrar la congelación antes de la primera observación. |
| Alcance | Un instrumento y un proveedor. F y R pueden tener errores grandes en fases activas. | Probar transportabilidad solo después de fijar una transformación y una evaluación por instrumento. El estudio no mide resultados de ejecución ni rentabilidad. |

## 8. Hipótesis y condiciones para cambiar el dictamen

Las calificaciones se refieren a la afirmación concreta y al alcance indicado. Las hipótesis prospectivas siguen abiertas incluso cuando un hecho histórico es reproducible.

| Afirmación contrastable | Clasificación | Base y condición de revisión |
|---|---|---|
| El historial contiene información de escala más allá de fase y duración en el EUR/USD examinado. | **Confirmada con evidencia suficiente** en ese histórico | LOG frente a CAL reduce 2,34 pips. Revisar si la auditoría de reloj o prefijos altera el resultado. |
| R es parcialmente predecible y se mejora el control ATR. | **Confirmada con evidencia suficiente** para el antecedente histórico | Cinco años y el contraste temporal R08 respaldan mejora media moderada. Una réplica congelada determina persistencia futura. |
| Se puede anticipar un desplazamiento F grande. | **Respaldada preliminarmente** | M80 mejora Brier y discrimina en todos los años. Elevar con una evaluación nueva frente a una referencia de escala bien calibrada. |
| Se puede ordenar R alta por encima de referencias competitivas. | **Respaldada preliminarmente** | AUC intragrupo superior en promedio. Exigir estabilidad de AP, Brier y calibración con prevalencia cambiante. |
| Se puede anticipar poca adversidad antes del extremo o el cruce posterior. | **No demostrada** | Las dos probabilidades logísticas pierden ante la frecuencia de fase. Exigir mejora incremental con objetivos separados y evaluación temporal. |
| Se conoce el lado dominante al abrir. | **No demostrada** | AUC 0,523 y peor Brier. Exigir utilidad incremental de probabilidades por lado, coherentes y calibradas. |
| Las fases favorables V3.1 y los alcances limpios son parcialmente ordenables. | **Respaldada preliminarmente** | Ventaja sobre frecuencia simple. Evaluar si persiste frente a una referencia que ya modela la escala. |
| Una buena V3.1 equivale a alcanzar limpiamente el P80 histórico. | **Refutada** para la definición auditada | Los 655 y 12 casos discordantes son contraejemplos. Una nueva definición constituiría otra hipótesis. |
| El orden temporal aporta señal única sobre C122. | **No demostrada** | Faltan controles de orden, presupuesto e igualdad de entradas. Exigir mejora frente a resumen invariante y secuencia permutada. |
| El Transformer compacto domina las demás familias. | **No demostrada** | Diferentes líderes según pérdida. Reabrir con una razón específica, pérdida congelada y varios pliegues y semillas. |
| La estructura se transporta a otros proveedores, pares y condiciones futuras. | **Pendiente de experimentación** | Hay variación por años, fases y regímenes. Requiere réplica externa sin adaptación retrospectiva. |

**Hipótesis científica central propuesta.** En el universo estudiado, la capacidad aparente de anticipar una oportunidad limpia puede explicarse en gran medida por la probabilidad de alcanzar una distancia relevante. La prueba decisiva es cuánto disminuye el error probabilístico al modelar de forma individual la adversidad manteniendo idéntico el pronóstico de alcance.

## 9. Metodologías adicionales y representaciones

### 9.1 Qué conservar y qué aislar

Conservar C122 como comparador, junto con una base corta de calendario, ATR, mediana y nivel objetivo. El menú de ablación propuesto usa la misma población, historial, modelos, calendario, función de pérdida y presupuesto. Se añade cada grupo al núcleo y se retira del conjunto completo. Se ensaya primero la interacción entre escala y cruces, evitando una búsqueda de todas las combinaciones.

| Grupo | Hipótesis y medidas disponibles antes de la apertura | Control de redundancia |
|---|---|---|
| Escala y compresión | ATR corto/largo y su cambio, volatilidad realizada, ancho de Bollinger o Donchian normalizado por ATR y duración. | Retirar familias completas. Comparar niveles frente a cocientes sin duplicar periodos muy correlacionados. |
| Morfología y cruces | Veces que el precio pasó al otro lado de la apertura previa, proporción de cierres por lado, excursiones relativas y momento del extremo de la fase terminada. | Calcular solo sobre fases previas. Separar cruces del ruido interno. No hacer de estos predictores nuevas penalizaciones de Q. |
| Eficiencia, momentum y aceleración | Neto absoluto dividido por suma de cambios absolutos, retornos con signo escalados y diferencia entre mitades. | Repetir con signos invertidos y variables simétricas. Definir tratamiento de denominadores nulos antes de ajustar. |
| Regímenes y vínculos entre fases | Edad del ancla, huecos, última fase completa y última del mismo tipo, tercil histórico de actividad y razón frente a su mediana. | Comparar una, dos y tres fases solo si la segunda demuestra beneficio. Ajustar límites en entrenamiento. |
| Espectro y wavelets | Energía de cambios en bandas fijas si hay una escala de oscilación estable. | Reservar para ventanas suficientemente largas con borde causal. Con 1–8 velas H1 la resolución es insuficiente para un espectro fiable. |
| Representación aprendida | Embeddings de secuencias, reconstrucción enmascarada y transferencia de morfología. | Preentrenar con prefijos de cada pliegue, congelar y comparar con PCA y un resumen simple. Aislar posible memorización de tiempo y máscaras. |

**Control específico del orden.** Comparar C122 solo, C122 más resúmenes invariantes al orden, C122 más una GRU M15 y la misma GRU con posiciones reordenadas en entrenamiento y evaluación. Conservar juntas las variables de una vela y su máscara. Eliminar o neutralizar marcas de posición, primera vela, progreso, huecos e indicadores acumulativos que reconstruyan el orden. Repetir en una versión de precio relativo mínimo y contrastar con un promedio de modelos tabulares de igual presupuesto. Una caída al permutar únicamente en prueba puede deberse a un cambio artificial de distribución.

### 9.2 Matriz de decisión para futuras metodologías

Las prioridades y costes son propuestas para CPU y miles de fases, sin extrapolar el número de velas al número de etiquetas independientes. Cada última columna define la comparación necesaria para conservar la opción. Se aplica además la regla común de la sección 10. Los métodos diferidos se descartan de la ronda actual si falta su requisito.

| Método | Hipótesis e información que busca | Adecuación a la muestra | Riesgo / coste | Valor y prioridad | Prueba exigida |
|---|---|---|---|---|---|
| Logística regularizada o aditiva con contracción | La actividad y los cruces previos explican cambios suaves en la limpieza. | Alta con pocos términos | Bajo / bajo | Alto, 1 | Ganar en Brier conjunto a alcance × frecuencia condicional ajustada. |
| Clasificación directa de extremos | Un límite binario capta colas ausentes en la mediana. | Media para P80, muy baja para cero adversidad | Medio / bajo | Alto como control, 1 | Superar al pronóstico de magnitud calibrado en Brier y conservar AP. |
| Modelo probabilístico en dos etapas | Descomponer frecuencia de alcance y trayectoria condicionada. | Alta para alcance, limitada para el segundo ajuste | Medio / bajo | Alto, 1 | Ganancia conjunta y condicional respecto de la referencia congelada. |
| Regresión por cuantiles | La dispersión depende de la fase y de ATR. | Alta para cuantiles centrales, media en colas | Medio / bajo | Alto, 2 | Menor pérdida de cuantiles y mejor puntuación de intervalo frente a cuantiles históricos escalados. |
| Distribución paramétrica o empírica condicionada | Las colas de R y F se ensanchan de forma predecible. | Media, empezar con residuos escalados | Medio / medio | Alto, 2 | Menor CRPS o puntuación ponderada de intervalos, sin deterioro de cobertura por fase. |
| Ensambles heterogéneos | Errores complementarios estabilizan extremos. | Alta con dos o tres componentes fijos | Medio / medio | Medio, 2 | Superar al mejor individual prefijado y a la media simple con pesos aprendidos solo en predicciones históricas externas al ajuste. |
| Multitarea | Escala y cruce comparten información sin perjudicar la dirección. | Media, pocos sucesos condicionales | Alto / medio | Medio, 3 | Ganar al ajuste separado con igual presupuesto y sin deterioro material de tareas protegidas. |
| Atención compacta | Un conjunto pequeño de velas anteriores importa más que el promedio. | Media en M15 | Medio-alto / medio | Medio, 3 | Ganar a GRU y agregación invariante con el mismo contexto y pérdida. |
| Mezcla de expertos | El régimen conocido al abrir cambia la relación entre actividad y riesgo. | Baja con expertos por fase, media con dos y contracción | Alto / medio | Condicional, 3 | Superar a interacciones suaves por régimen, sin expertos vacíos ni asignación futura. |
| Temporal Fusion Transformer [12] | Covariables conocidas y estados pasados explican varios horizontes relacionados. | Baja con un solo horizonte y series cortas | Alto / alto | Bajo, diferir | Requiere varios horizontes justificados y superar a cuantiles tabulares y GRU. |
| PatchTST [13] | Segmentos de una historia larga concentran patrones repetibles. | Baja en las fases actuales | Alto / alto | Bajo, diferir | Exigir historias largas, ventaja sobre parches promediados y superación del control de orden. |
| N-BEATS y N-HiTS | Descomponer persistencia y variación entre escalas en una serie regular de rangos. | Baja si se intercalan fases heterogéneas | Alto / medio-alto | Bajo, diferir | Primero construir una serie homogénea y superar al control autorregresivo y HAR adaptado. |
| CNN multidimensional | Existe estructura local entre escalas y periodos ordenables. | Baja si la vecindad de indicadores es arbitraria | Alto / alto | Bajo, diferir | Superar TCN 1D y comprobar robustez a permutar ejes sin orden natural. |
| Autoencoder | Comprimir ruido conserva señal escasa. | Media con dimensión baja | Medio / medio | Bajo, diferir | Mejorar el objetivo futuro frente a PCA y variables originales. El error de reconstrucción no basta. |
| Autosupervisión | Reconstruir fragmentos previos mejora el aprendizaje con pocas etiquetas. | Media, muchas velas dependientes | Alto / alto | Condicional, 3 | Mejorar sobre inicio aleatorio y PCA a igual presupuesto, sin usar el futuro ni como dato sin etiqueta. |
| Aprendizaje contrastivo | Dos vistas válidas de una fase preservan su escala y geometría. | Baja hasta validar transformaciones | Alto / alto | Bajo, diferir | Ganar en predicción temporal con vistas que preserven lado, amplitud y orden de cruces. |
| Aprendizaje por refuerzo | Optimizar una política secuencial bajo estados, acciones y recompensas. | Fuera del problema actual de pronóstico | Muy alto / muy alto | Sin prioridad | Excluir en esta etapa. Requeriría otro objetivo, entorno y evaluación de políticas. |

### 9.3 Pronóstico conjunto y calibración

1. **Salidas coherentes.** Para un objetivo fijo y adversidad del 20 %, los resultados limpios alcista y bajista son mutuamente excluyentes. Estimar probabilidad de alcance, limpieza dado alcance y lado dado alcance limpio. Sus productos generan las dos probabilidades y el complemento da «ninguno». Comparar con una logística multinomial regularizada. Etiquetar aparte los órdenes intraminuto inciertos. Permitir alcanzar ambos extremos cuando solo se pregunta por magnitud.
2. **Distribuciones.** Para U y D modelar marginales no negativas y, solo si se necesita coherencia conjunta, una distribución de pares condicionada en el pasado. De cada par derivar R = U+D y F = máximo(U,D). Sumar cuantiles marginales no produce en general el cuantil de la suma. Los extremos por sí solos tampoco identifican el orden. Mantener salidas específicas de primer alcance.
3. **Adversidad.** Estimar por separado masa en cero y distribución de valores positivos antes y después del extremo. Distinguir adversidad respecto a T antes del primer alcance y respecto a F en V3.1. F, el lado y los hitos realizados son etiquetas y nunca predictores de la misma fase.
4. **Calibración.** Ajustar una transformación logística de la puntuación en pronósticos cronológicos fuera del ajuste, dentro del tramo de entrenamiento. Probar isotónica solo si se acumulan suficientes positivos. Medir Brier, pérdida logarítmica, promedio predicho frente a observado, intercepto y pendiente de calibración, curvas de fiabilidad con bandas por bloques, AP y AUC. Evaluar el producto final además de los factores [6–8].
5. **Incertidumbre.** Pronosticar cuantiles 0,10, 0,50, 0,80 y 0,90, evitar cruces y evaluar pérdida asimétrica por cuantil. Para el intervalo central del 80 % informar cobertura, anchura y puntuación de intervalo. Examinar una recalibración móvil de residuos con datos cerrados si hay deriva [14]. Los intervalos de una observación futura son distintos de los intervalos de incertidumbre sobre el MAE. La dependencia temporal impide prometer cobertura condicional exacta.
6. **Independiente antes de compartido.** Empezar con cabezas separadas y un modelo condicional sencillo. Una representación compartida solo se justifica si gana frente a esos controles con idéntico presupuesto. La amplitud puede dominar el gradiente y ocultar pérdida de calidad en el objetivo raro.

## 10. Hoja de ruta experimental priorizada

**Propuesta de la auditoría, pendiente de ejecución y congelación.** Las cifras siguientes expresan márgenes de diseño sugeridos. No se aplicaron retrospectivamente para declarar resultados ganadores.

### Reglas comunes

- Usar únicamente 2016–2024 para desarrollo. Repetir el esquema expansivo con años externos 2020 a 2024. Dentro de cada prefijo, seleccionar y calibrar con pronósticos cronológicos generados por modelos que aún no vieron la observación correspondiente. Registrar el historial mínimo disponible. Si falta contexto para calibrar, reducir ambos competidores al mismo calendario o mantener la probabilidad original según una regla fijada antes de entrenar.
- Mantener fase completa, precio BID de apertura, criterios simétricos para ambos lados, matriz de elegibilidad, fechas, características causales, escaladores y presupuesto iguales en cada pareja. Al cortar en el instante t, admitir solo etiquetas disponibles y finalizadas antes de la emisión. Purgar las que atraviesen la frontera. Someter la disponibilidad de la última vela a un control con retraso de un minuto.
- Conservar resultados por fila y por semilla. Para ajustes estocásticos proponer semillas 17, 37, 67, 97 y 127. Fijar de antemano si el candidato será la media de probabilidades, y contabilizar su coste total. Las semillas no multiplican el tamaño muestral.
- Δ = pérdida del candidato menos pérdida del control. Estimar intervalos pareados por bloques de cuatro semanas, con una y ocho como sensibilidad. Analizar por año, fase y tercil previo. Un contraste primario. Ajustar los secundarios de cada familia mediante Holm y registrar también resultados desfavorables.
- Para pasar de desarrollo a réplica, proponer como márgenes δ una reducción absoluta de 0,001 en Brier para el evento principal, 0,10 pip en MAE de amplitud o 1 % relativo en puntuación de intervalo. Son criterios de relevancia técnica para evitar perseguir diferencias minúsculas. Antes de congelar, justificar los márgenes con resolución y potencia y no cambiarlos tras empezar la prueba.
- Exigir que el límite superior del IC de Δ quede por debajo de −δ y mejora en al menos cuatro de cinco años de desarrollo. Si el límite inferior supera −δ se descarta la mejora mínima bajo ese diseño. En otro caso el resultado es inconcluso. Los años favorables son un control de estabilidad, no cinco réplicas independientes. Si el intervalo incluye tanto beneficio como perjuicio relevantes, no inferir equivalencia. En la confirmación prospectiva manda el contraste primario congelado, sin seleccionar años.

### Experimentos y dependencias

| Orden y coste | Hipótesis, datos y método | Comparador y controles | Evaluación y condición de finalización |
|---|---|---|---|
| 0 · Integridad, bajo a medio | El reloj y los campos de entrada son reproducibles por prefijo. Revisar C03, agenda y matriz completa. Recuperar resultados R09 por fila si se va a inferir sobre redes. | Archivo íntegro frente a prefijo y futuro modificado. Comprobar origen, antigüedad y máscaras. | Exigir cero infracciones temporales y paridad numérica documentada. Investigar cada discrepancia. El estudio histórico puede continuar bajo reloj provisional. Exigir confirmación para certificar fechas. |
| 1 · R09.8, bajo | La geometría pasada individualiza la limpieza una vez controlada la probabilidad de alcance. Usar la cohorte común y los factores fijados en la sección 14. Depende del control 0. | Mismo pronóstico de alcance en ambos lados del contraste. Referencia condicional por fase y actividad con contracción. Añadir un solo bloque de cruces. | Primaria Δ Brier conjunta. Secundarias Brier condicional, pérdida logarítmica, AP y calibración. Bloques y regla común. Concluir al terminar los cinco pliegues y las dos cotas. Si falla la parte condicional, conservar la referencia simple. |
| 2 · Distribución, medio | La escala anticipa incertidumbre de R y F. Estimar cuantiles y comparar objetivo en pips frente a R/ATR con pérdida ponderada por ATR. Depende de 0. | Cuantiles históricos escalados por ATR, LOG con residuos históricos y XGB C122. Mismas fases dentro de cada objetivo. | Puntuación de intervalo del 80 % primaria, pérdida por cuantil y cobertura secundarias. Ganancia relativa de la regla común y cobertura global entre 77 y 83 % como criterio propuesto. Terminar tras una comparación congelada y su desglose. |
| 3 · Información temporal, medio a alto | El orden de M15 aporta información adicional. Aplicar los controles de orden de 9.1 en una fase completa. Depende de 0 y de disponer de salidas por fila. | MLP C122, promedio sin orden, GRU ordenada y permutada de igual capacidad. Separar efecto del promedio entre semillas. | Δ MAE frente al control tabular y prueba secundaria frente a permutación. Exigir margen común y evidencia de orden tras corrección. En caso contrario detener ampliación de secuencias. |
| 4 · Lados y multitarea, medio a alto | Una representación compartida mejora las probabilidades coherentes de limpio alcista, limpio bajista y ninguno. Condicionada a resultados útiles de 1 y 2. | Logística multinomial y modelos separados con factorización, iguales datos y pesos de pérdidas prefijados. | Brier multiclase como suma por clase, pérdida logarítmica, calibración lateral y MAE protegido. Umbral propuesto de 1 % relativo en Brier multiclase, sin degradar el MAE más de 0,10. Detener ante transferencia negativa. |
| 5 · Confirmación, coste de cómputo bajo y espera alta | La única mejora seleccionada persiste en fechas nuevas. Depende de 0 y de la decisión primaria de desarrollo. | Un candidato y un control inmutables. Si no emerge ganancia condicional, verificar la referencia de magnitud frente a su control en un protocolo separado. | Una lectura al horizonte fijado por potencia. IC pareado, declaración de éxito, descarte o incertidumbre según el margen congelado. No cambiar a un modelo secundario cuando se conoce el resultado. |

## 11. Protocolo de validación independiente

**Estado de la reserva.** R08 ya observó las etiquetas de 2025–2026. Que el programa R09.7 no las consultara durante su entrenamiento no elimina la exposición del equipo a métricas anteriores. Se documenta exposición para selección futura, sin inferir automáticamente fuga en el ajuste original. El paquete M15 mezcla años. La auditoría recortó al prefijo histórico para sus cálculos y no abrió una segunda evaluación de la reserva.

1. **Separar.** Dejar 2025–2026 fuera de selección, calibración, umbrales, rediseño de etiquetas, elección de ensamble y descarte de variantes. Usar un directorio de desarrollo que termine en 2024. Guardar una reserva nueva sin permisos de lectura para los procesos de selección.
2. **Congelar.** Registrar en un commit fechado el objetivo primario, población, cortes, zona horaria, reglas de precio y orden, identificador de datos, transformaciones, código, dependencias, semillas, pesos, referencia, calibración, margen, tamaño y plan de análisis. Publicar huellas de artefactos y pruebas de prefijos. Verificar la hora del proveedor antes de afirmar certificación.
3. **Fijar el horizonte antes del primer dato.** Simular potencia con bloques de pérdidas históricas pareadas del candidato ya elegido y estructura estacional preservada. Para inferir una reducción superior a δ, usar como alternativa de planificación un efecto mayor, por ejemplo 2δ, y exigir al menos 80 % de potencia al nivel bilateral de 5 %. Establecer un número fijo de semanas que cubra al menos un ciclo anual y un final de calendario. Si la potencia resulta inviable, documentar el límite y no prometer confirmación en un año.
4. **Reservar futuro real.** El primer año candidato es 2027 solo si la congelación precede a la primera observación y ese tramo permanece intacto. De lo contrario se empieza en la primera frontera posterior a la congelación. El arranque debe especificar cómo se forma el historial. Si se excluye por completo la etapa expuesta, iniciar una acumulación prospectiva hasta disponer de las 252 fases comparables y evaluar a continuación. Otra política admisible, si queda congelada, es inicializar un estado causal automático con precios pasados sellados, sin acceso de los investigadores a nuevas métricas ni ajuste de parámetros. Declarar la política elegida antes de empezar.
5. **Emitir sin mirar resultados.** Para cada fase registrar antes de su primer movimiento el sello de tiempo, versión, fuentes cerradas, objetivo, probabilidades y estado de disponibilidad. Sellar los pronósticos aun si luego se pierde cobertura. Actualizar solo las historias rodantes autorizadas. No realimentar resultados al ajuste salvo que exista un protocolo prospectivo separado de actualización.
6. **Evaluar una vez.** Reunir predicciones y etiquetas al cierre fijado. Informar faltantes, empates, casos inciertos, cobertura, pérdidas emparejadas, intervalos y todas las variantes registradas. Si se introduce un cambio material después de observar resultados, archivar el estudio como desarrollo y abrir otra reserva cronológica.

## 12. Referencias científicas y aplicación

Los métodos estadísticos y los antecedentes empíricos orientan el diseño. Los resultados numéricos de este informe proceden de los datos del proyecto. La hipótesis sobre la separación de magnitud y adversidad, el diagnóstico de T, los márgenes y el orden de experimentación son propuestas propias de esta auditoría.

1. Andersen y Bollerslev (1998). [Deutsche Mark–Dollar Volatility. Intraday Activity Patterns, Macroeconomic Announcements, and Longer Run Dependencies](https://doi.org/10.1111/0022-1082.85732). *Journal of Finance*. Motiva controlar efectos intradía y separar actividad previa de estacionalidad. Otro par y periodo.
2. Alizadeh, Brandt y Diebold (2002). [Range-Based Estimation of Stochastic Volatility Models](https://doi.org/10.1111/1540-6261.00454). *Journal of Finance*. Fundamenta estudiar el rango como medida de escala. El rango pierde el orden de los extremos.
3. Corsi (2009). [A Simple Approximate Long-Memory Model of Realized Volatility](https://doi.org/10.1093/jjfinec/nbp001). *Journal of Financial Econometrics*. Justifica una referencia parsimoniosa a varias escalas. El HAR adaptado local utiliza otra variable y otra frecuencia.
4. Tashman (2000). [Out-of-sample tests of forecasting accuracy](https://doi.org/10.1016/S0169-2070(00)00065-0). *International Journal of Forecasting*. Orígenes sucesivos y separación de diseño y prueba.
5. Gneiting (2011). [Making and Evaluating Point Forecasts](https://doi.org/10.1198/jasa.2011.r10138). *JASA*. Vincula pérdida absoluta y mediana, pérdida cuadrática y media, y pérdida asimétrica y cuantiles.
6. Gneiting y Raftery (2007). [Strictly Proper Scoring Rules, Prediction, and Estimation](https://doi.org/10.1198/016214506000001437). *JASA*. Base para Brier, puntuaciones de distribución y de intervalos.
7. Gneiting, Balabdaoui y Raftery (2007). [Probabilistic forecasts, calibration and sharpness](https://doi.org/10.1111/j.1467-9868.2007.00587.x). *JRSS B*. Motiva estudiar simultáneamente fiabilidad y concentración de los pronósticos.
8. Saito y Rehmsmeier (2015). [The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets](https://doi.org/10.1371/journal.pone.0118432). *PLOS ONE*. Lectura de precisión y cobertura junto a la prevalencia.
9. Künsch (1989). [The Jackknife and the Bootstrap for General Stationary Observations](https://doi.org/10.1214/aos/1176347265). *Annals of Statistics*. Sustenta el uso de bloques con dependencia. No garantiza que cuatro semanas sean óptimas para estos datos.
10. White (2000). [A Reality Check for Data Snooping](https://doi.org/10.1111/1468-0262.00152). *Econometrica*. Explica el sesgo de escoger la mejor alternativa tras muchas pruebas.
11. Hansen (2005). [A Test for Superior Predictive Ability](https://doi.org/10.1198/073500105000000063). *Journal of Business & Economic Statistics*. Contraste global propuesto para una familia registrada cuando se disponga de todas las pérdidas.
12. Lim, Arık, Loeff y Pfister (2021). [Temporal Fusion Transformers for interpretable multi-horizon time series forecasting](https://doi.org/10.1016/j.ijforecast.2021.03.012). *International Journal of Forecasting*. Referente experimental para varios horizontes. La aplicación a una única fase requiere justificación adicional.
13. Nie, Nguyen, Sinthong y Kalagnanam (2023). [A Time Series is Worth 64 Words](https://openreview.net/pdf/2e4e6db8733d24f382a7e57c9b3d53d7e0061ade.pdf). *ICLR*. La segmentación se propone para historias largas. No acredita un beneficio con unas pocas velas H1.
14. Gibbs y Candès (2021). [Adaptive Conformal Inference Under Distribution Shift](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html). *NeurIPS*. Alternativa para estudiar deriva de cobertura. Su adaptación al calendario de fases requeriría validación propia.

## 13. Dictamen científico final

**Se cierra la auditoría hasta R09.7 con evidencia histórica favorable para la magnitud y con validación predictiva pendiente para la trayectoria.** La dispersión probable de precios conserva información del pasado. El promedio de modelos mejora modestamente una referencia de volatilidad competitiva. No se identifica un ganador neuronal estable. No se acreditó que la secuencia ordenada aporte información irreemplazable frente a C122, ni que pueda anticiparse de forma fiable el lado o el cruce adverso desde la entrada.

La decisión metodológica propuesta es conservar los resultados de amplitud, distinguir la calificación al final de la fase del alcance de un objetivo previsible y someter la adversidad incremental a una prueba exigente. Se mantiene el carácter científico de los resultados. No hay una certificación de desempeño futuro.

## 14. Siguiente experimento de mayor valor · R09.8 propuesto

**Pregunta primaria.** Con idéntica probabilidad pronosticada de alcanzar el P80 histórico de F, ¿los cruces de la apertura y la morfología de la fase previa reducen el error al anticipar que se alcanzará antes de superar un adverso del 20 %?

| Elemento | Especificación propuesta antes de ejecutar |
|---|---|
| Población | Mismas 6.185 fases de contraste para comparabilidad. Segunda evaluación, separada, con todas las fases de historial suficiente incluidos empates cuando se pueda medir el evento. |
| Resultado | Alcance limpio por algún lado hasta el fin de la fase. Cota segura primaria y posible como sensibilidad. Mantener V3.1 sin cambios. |
| Factor común | La misma probabilidad de M ≥ 80 para todos, ajustada con el prefijo. Fijar el modelo LINEAL_p1 reproducido. Para usar esa probabilidad como entrada de calibración, generarla cronológicamente fuera del ajuste. |
| Referencia | Estimar la fracción limpia de alcances con efectos regularizados de fase, duración y actividad previa. Mantener el producto con frecuencia global histórica como control secundario. |
| Candidato | Mismo modelo de referencia más un bloque fijo de la fase terminada. Contar cambios del signo no nulo de cierres respecto de su apertura, fracción de cierres por encima, eficiencia absoluta y asimetría entre mechas superiores e inferiores normalizada por rango acumulado. Definir ceros, huecos y empates antes de calcular. |
| Contraste | Brier del producto candidato menos Brier del producto de referencia en **todas** las fases. Análisis secundario condicionado a alcances, fiabilidad y desgloses. Ninguna selección por el resultado futuro para emitir. |
| Decisión | Aplicar la regla de la sección 10. Si solo mejora el pronóstico de alcance o la ganancia queda indeterminada, mantener el modelo más sencillo y registrar la falta de evidencia incremental. |

Esta propuesta mejora el control ya ejecutado en 4.4. Allí se empleó una fracción histórica global y se probó la logística condicional de 62 variables. Aquí se exige que la geometría aporte valor después de controlar fase, duración y actividad. **R09.8 queda diseñado, pendiente de ejecución.**
