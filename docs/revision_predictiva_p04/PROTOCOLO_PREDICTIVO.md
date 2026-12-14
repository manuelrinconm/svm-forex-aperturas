# Protocolo predictivo propuesto para P05

## Qué se quiere anticipar

**Estado de diseño.** Requiere ratificación, control horario y autorización antes de entrenar. Cada pronóstico se emite a C = T−1 minuto para una apertura de EUR/USD BID. T es 09:00 en Asia/Tokyo, 08:00 en Europe/London u 08:00 en America/New_York. La variable de resultado utiliza exclusivamente [T, T+30 min). Cada fila conserva fecha local, fecha UTC de T, plaza y versión de reloj.

La magnitud d es el valor absoluto del último cierre menos la primera apertura en pips. Para d positivo se orienta el camino por el signo del desplazamiento final y se mide la mayor caída desde un máximo previo. Las cotas m_inf y m_sup recogen los órdenes de precios compatibles con cada OHLC. Se conservan u_inf = d/(d + m_sup) y u_sup = d/(d + m_inf). Para d cero, u_inf = u_sup = 0 y m queda indefinido. El signo sólo pertenece al diagnóstico posterior.

**Por qué separar escala y geometría.** Considérese el camino local P(t) = P(0) + σ Z(t), con σ positivo constante en cada apertura y forma aleatoria Z de distribución común independiente de σ. Multiplicar la trayectoria por σ multiplica d y ambas m por σ. Las dos u permanecen idénticas. En este ejemplo puede haber predictibilidad de escala con forma invariable en distribución. Una deriva relativa, saltos o cambios de dependencia podrían romper la invariancia. Es una explicación matemática posible, sin afirmar que el EUR/USD siga ese proceso [5, 8, 11–12].

**Límite de información.** Si dos aperturas con la misma historia admisible reciben noticias distintas a partir de T, sus recorridos pueden divergir incluso con la misma escala previa. Hay incertidumbre residual. Para la pérdida absoluta, la mejor predicción posible con esa historia es su mediana condicional. Si ésta coincide con la de una referencia simple, la complejidad adicional no reducirá el error esperado, aunque sí podrían cambiar las colas [12–13].

**Pregunta principal.** ¿Mejoran las estimaciones de mediana de d de un modelo pequeño respecto de referencias históricas y de actividad? **Pregunta secundaria.** ¿Reducen E30 y X30 el error para ambas cotas de forma sobre controles que ya describen la escala? La decisión se toma por plaza. Se registra siempre el vector completo y el soporte de cada comparación.

## Alternativas de formulación

| Opción | Qué permite | Riesgo y decisión |
|---|---|---|
| A. Vector V2 directo | Preserva los tres componentes y las cotas | Una pérdida conjunta con pesos arbitrarios ocultaría fallos. Conservar como contrato de salida |
| B. Ecuaciones separadas | Medianas de d, u_inf y u_sup con pérdidas interpretables | Diseño inicial. Estimar por separado no supone independencia probabilística. Imponer orden y soporte |
| C. Superación conjunta | Probabilidades de amplitud suficiente y retroceso moderado | Útil como sensibilidad preregistrada. Depende de umbrales y debe respetar casos ambiguos |
| D. Clase alta V2.1 | Interfaz sencilla por consenso de terciles | Pierde distancia a cortes y mezcla desacuerdo con incertidumbre. Conservar sólo como descripción |
| E. Distribución conjunta | Dependencia, colas y probabilidad de combinaciones | Mejor extensión científica si hay soporte. Coste de estimación alto con pocos años y colas escasas |
| F. Secuencial | Descomponer escala y forma condicional | Requiere predicción de primera etapa generada fuera de su ajuste o integración sobre d. El d observado en T+30 filtraría futuro |

**Elección.** Usar A para devolver resultados y B para medir por separado el error. Investigar E con resultados C sólo después de demostrar que la escala supera la referencia. La letra C del dictamen de forma designa reformulación de la pregunta, distinta de la alternativa C de esta tabla.

La decisión entre medianas y distribuciones depende de la pérdida. El MAE identifica una mediana condicional. Una diferencia de medias entre terciles puede proceder de las colas aunque las medianas apenas varíen. Preservar como sensibilidad el cuantil 0,90 con pérdida de cuantiles preespecificada. Evitar convertirlo en nuevo criterio principal al conocer los resultados [13–16].

## Tiempo, elegibilidad y causalidad

**Prueba de disponibilidad.** Guardar hora original, offset, regla IANA y versión de tzdata. Documentar si el sello identifica el comienzo o final del minuto, su lado BID, el tiempo de cierre y la hora a la que el valor final íntegro llegó al proceso. La vela iniciada en T−2 cierra exactamente en C. Con latencia positiva podría no estar disponible en C. Exigir hora efectiva de recepción ≤ C y política determinista de empates. Sin evidencia, la evaluación sólo tendría sentido como ejercicio retrospectivo de datos ideales y queda pendiente.

Verificar cambios horarios europeos y estadounidenses, semanas de desajuste, medianoche UTC en Tokio, reaperturas semanales y cierres del proveedor. Las 17 reaperturas documentadas bajo Europe/Helsinki respaldan una hipótesis. Una cadencia regular tampoco demuestra la semántica del sello. Si falta la última vela en tiempo real, registrar indisponibilidad. Un desfase adicional exige versión separada, acuerdo previo y regeneración coherente.

**Tres conjuntos por plaza.** El universo de agenda se construye sin consultar el futuro. La elegibilidad al corte usa sólo las entradas necesarias y su calidad. El soporte de puntuación es la intersección posterior con la etiqueta completa. Conservar motivo y denominador en cada etapa. El campo `elegible` de P01 incorpora post30 y queda prohibido en X, en las decisiones de emisión y en el ajuste de historiales de entradas.

El contraste principal usa 60 minutos previos. Repetir sobre 30 con las variables disponibles como análisis de cobertura y sobre la intersección 30/60/120 como sensibilidad. Declarar la cobertura por lunes de Tokio y horario de Nueva York. Informar fallos de datos por separado de ceros matemáticos, mercado cerrado y falta de memoria. Los pronósticos ausentes no reciben error cero.

Antes de ajustar, mutar o retirar todas las filas posteriores al corte en pruebas controladas. Deben permanecer idénticas las entradas, su estado de emisión y las referencias causales. Revisar orden, duplicados, precisión, cierres y offsets, e impedir que el primer o último día se completen con datos excluidos.

## Calendario y particiones

**Desarrollo retrospectivo.** Agrupar las tres aperturas por fecha UTC de T. Generar los cinco bloques externos siguientes, con un ajuste al inicio de cada año y parámetros fijos durante ese año. Los periodos ya conocidos sólo sirven para comparar procedimientos. Los meses de prueba nunca intervienen en la selección de la misma partición.

| Ajuste expansivo | Evaluación anual | Última validación interna admisible |
|---|---|---|
| 2016–2019 | 2020 | 2019 |
| 2016–2020 | 2021 | 2020 |
| 2016–2021 | 2022 | 2021 |
| 2016–2022 | 2023 | 2022 |
| 2016–2023 | 2024 | 2023 |

**Selección interna.** Primera historia 2016–2017, validaciones anuales desde 2018 hasta el año anterior al externo. Para cada pliegue reconstruir transformaciones, escalas, cortes y dependencias únicamente con datos entonces disponibles. Comparar configuraciones por MAE medio de años internos ponderados por igual. Los empates favorecen menos variables y mayor penalización. Guardar todas las variantes intentadas. Queda prohibida la validación aleatoria [17–18].

**Purga.** Por evento registrar intervalos de barras [C−h,C), anclas adicionales y etiqueta [T,T+30), con horas de disponibilidad. Si una fila de ajuste comparte barras directas o etiquetas con el bloque de evaluación, retirar de ajuste su fecha UTC completa. Exigir madurez de toda etiqueta empleada antes de la primera predicción del bloque. Aplicar igual regla en validación interna y entre plazas. Un intervalo que termina exactamente al inicio de otro es disjunto.

La historia compartida de normalización y los parámetros de entrenamiento son estado causal. Recalcularlos por partición y registrar su procedencia. Permitir que una prueba use sólo estado disponible de su pasado. Para nuevas entradas que reutilicen barras de otra sesión, incluir esas barras en la purga. Cuantificar pérdidas por corte y ampliar el margen si se acredita demora de publicación. Exigir cero solapamientos indebidos y cero modificaciones retrospectivas de predicciones.

## Referencias y modelos candidatos

Por plaza y componente evaluar las mismas fechas. Para comparaciones primarias, todas las referencias usan la misma cohorte de 60 minutos que el candidato. La mediana de un número par se define por la media de los dos valores centrales. El cuantil usa interpolación lineal y los empates en cortes quedan abajo.

| Código de diseño | Método reproducible | Razón |
|---|---|---|
| B0 | Mediana de 2016–2019 fija para los años externos. En validación interna, historia inicial 2016–2017 | Referencia anterior a cada evaluación |
| B1 | Mediana expansiva con etiquetas maduras al cierre de la jornada UTC anterior | Adaptación causal documentada |
| B2 | Terciles de A30 y mediana por grupo calculados sólo en ajuste de cada pliegue. Si n < 30, volver a la mediana del ajuste y contar el caso | Referencia de actividad sencilla y exigente |
| B3 | Regresión de mediana sobre ln(1 + A30) con dos bisagras en sus terciles de ajuste | Controlar curvatura de escala |
| M1 | B3 más R lineal | Medir contexto adicional de una hora |
| M2 | M1 más E30 y X30 lineales | Evaluar geometría sobre escala en ambas cotas |

Las columnas se centran y escalan con mediana y rango intercuartílico del ajuste. Si el rango es nulo se excluye el término en ese ajuste y se registra. Para B3, M1 y M2 minimizar la media del error absoluto sobre Y escalada por su rango intercuartílico de ajuste, más λ por suma de coeficientes al cuadrado, sin penalizar intercepto. Si la escala de Y se anula, usar la mediana y declarar degeneración. Elegir λ entre 0, 0,01 y 0,1 sólo en los pliegues internos. Conservar eventos y registrar cualquier fallo del optimizador.

La decisión primaria para d corresponde a M1. La de forma corresponde a M2. No seleccionar el mejor entre M1 y M2 en el año de prueba. Imponer d ≥ 0, truncar las formas a [0,1] y, si se cruzan, proyectarlas a su promedio común. Publicar frecuencia y pérdida antes y después de la proyección fijada.

## Modelos alternativos y ausencias

**Orden de complejidad.** La regresión cuantílica regularizada encaja directamente con el MAE y tolera asimetría. B3 ya admite curvatura sencilla. Un modelo aditivo generalizado con pocos grados de libertad sería un control posterior si los perfiles no lineales se repiten. Un árbol somero puede representar umbrales e interacciones, pero cambios pequeños de muestra desplazan los cortes.

Random Forest y Gradient Boosting añaden flexibilidad e hiperparámetros con apenas unas 900 a 1.000 observaciones iniciales comunes por plaza. Reservarlos para un contraste añadido y registrado, con complejidad y calibración seleccionadas sólo internamente. La SVM tampoco obtiene prioridad por el nombre del proyecto. Un modelo jerárquico podría compartir información entre plazas con interceptos y efectos de escala propios. Su validación debe retener las tres plazas de cada día juntas.

**Datos ausentes.** Bloque incompleto o recibido tarde implica pronóstico ausente con motivo. Si un modelo auxiliar requiere un retroceso previo indefinido ante d₀ = 0, usar dos ramas explícitas, una de cero y otra de retroceso definido, o evaluarlo sólo en su soporte pareado. En ninguna rama se reemplaza por cero un retroceso desconocido. Conservar los 40 ceros de d posterior observables en la evaluación de d y u. La medición de m se condiciona a d positivo y declara el denominador.

Separar pérdidas sobre la intersección, cobertura propia de cada método y cambio de composición frente a la agenda. Para comparar ventanas de 30 y 60 minutos, informar el resultado de ambas sobre fechas comunes y el rendimiento descriptivo de la cohorte adicional por separado. Ponderar ausencias exigiría modelar el mecanismo, demostrar soporte positivo y obtener autorización específica. La falta total de lunes invernales de Tokio con 120 minutos impide recuperar esa población mediante ponderación simple.

**Interacciones.** Registrar como máximo una sensibilidad posterior de actividad por eficiencia, centrando los componentes con estadísticas internas. Debe competir contra M2 de idéntico soporte. La presencia de una celda extrema o un cambio de signo en P04 carece de fuerza confirmatoria.

## Pérdidas y decisión cuantitativa

**Reglas propuestas, aún sin calibración operacional.** Para cada plaza, método y objetivo calcular MAE en unidades originales. Informar también mediana y percentil 90 del error absoluto, sesgo mediano, cobertura, n por año y error por lunes y régimen horario. Dar peso 1/5 a cada MAE anual al resumir 2020–2024. Publicar también el resultado por evento. Un denominador de referencia nulo deja indefinida la mejora relativa.

**Margen de investigación.** Para d proponer reducción superior al 2 % del MAE de cada referencia. Definir por fecha el contraste D = 0,98 × error absoluto de referencia − error absoluto de M1. Para cada u proponer mejora absoluta superior a 0,005 y D = error de referencia − error de M2 − 0,005. Estos márgenes expresan una exigencia de mejora reproducible y resolución de medio punto porcentual de forma. Son decisiones de diseño sujetas a ratificación. La incertidumbre intravela se examina aparte. Sensibilidades descriptivas de 0 y 5 % para d y de 0 y 0,010 para u.

**Familia registrada.** Por plaza, cuatro contrastes de M1 para d frente a B0–B3. Para cada cota, cinco de M2 frente a B0–B3 y M1. En total 3 × (4 + 2 × 5) = 42 pruebas unilaterales de media D ≤ 0. Corregir los 42 valores p con Holm a 0,05. Conservar valor 1 para comparaciones imposibles y registrar el motivo. Las alternativas de sensibilidad no sustituyen un fallo del protocolo.

**Soporte propuesto.** Exigir en cada plaza y año al menos 90 % de la agenda con pronóstico y resultado del contraste, 200 fechas puntuables y, en Tokio, al menos 80 % de cada estrato de lunes por hora neoyorquina cuando haya agenda. Un tramo inferior motiva dictamen inconcluso para generalización. Registrar por separado la cobertura de emisión a C. Antes de ratificar, contrastar esos mínimos con el calendario y la precisión requerida. Nunca retirar observaciones por la magnitud de su error.

## Incertidumbre, potencia y reglas de parada

**Comparación emparejada [19–22].** Usar las fechas UTC de agenda con máscara por contraste. Remuestrear en conjunto las tres plazas y todos los métodos. Propuesta de 20.000 réplicas mediante bloques circulares de 10 fechas hábiles dentro de cada año, con sensibilidades de 5 y 20, semilla 4205 y PCG64. Recalcular numeradores y denominadores al extraer bloques. Las métricas anuales se promedian con pesos iguales. Los estratos anuales admiten distinta media y variabilidad, pero presuponen estabilidad local suficiente.

Para cada contraste obtener el estadístico observado T = media de D con el promedio anual fijado. Usar T* − T como distribución centrada del error de remuestreo. Calcular p unilateral = (1 + número de réplicas con T* − T ≥ T)/(B + 1). Publicar intervalos básicos puntuales del 95 %, límites simultáneos conservadores por Bonferroni y p ajustadas por Holm. Las réplicas con soporte nulo o varianza degenerada deben invalidar la inferencia correspondiente. La incertidumbre condiciona a los pronósticos generados y al diseño explorado. No cubre una búsqueda ilimitada ni garantiza estabilidad futura.

**Potencia previa.** Una vez autorizado el desarrollo, estimar sólo con validación interna la desviación de largo plazo del diferencial diario, conservando máscaras y dependencia. Para una mejora adicional δ sobre el margen, aproximar n requerido por [(z de 1−0,05/42 + z de 0,80) × σ de largo plazo / δ]². Registrar δ adicional de 2 % del MAE base para d y 0,005 para u. Contrastar con simulación de bloques de pérdidas internas antes de congelar. Sin pérdidas autorizadas la potencia es desconocida.

**Avance exploratorio por plaza.** Exigir soporte, potencia prevista de 80 %, D positivo y p ajustada ≤ 0,05 frente a todas las referencias exigidas, mejora bruta en al menos cuatro de cinco años por comparación y signo agregado robusto bajo sensibilidades. Para forma se exigen ambas cotas. Un límite superior simultáneo de D ≤ 0 frente a un control requerido descarta alcanzar el margen de ese candidato en el diseño. Los demás casos quedan inconclusos. Cualquier fuga invalida el ensayo. La confirmación exige un tramo genuinamente nuevo, tamaño prefijado y permiso independiente.

## Extensión probabilística y actualización posterior

**Hipótesis conjunta secundaria.** Después de validar escala, separar masa en d = 0 y, para d positivo, estudiar la ley de (d, m_inf, m_sup) imponiendo 0 ≤ m_inf ≤ m_sup. Derivar ambas u de cada realización coherente. Una mediana de cocientes no equivale al cociente de medianas. Comparar con la distribución empírica condicionada por plaza y tercil de actividad, ajustada con datos anteriores.

Como ejemplo preregistrable, fijar por plaza a en el tercil superior de d del ajuste y b en la mediana de m_sup entre d positivos del ajuste. Exigir a positivo. Hay éxito geométrico seguro si d ≥ a y m_sup ≤ b. Es posible si d ≥ a y m_inf ≤ b. Los casos intermedios aportan una banda de identificación. Estimar por separado las dos probabilidades ordenadas. La incertidumbre de la trayectoria impide convertir los ambiguos en fracasos o suponer un orden aleatorio de extremos.

Para cada indicador observable medir Brier y calibración con grupos prefijados. Para cuantiles usar pérdida asimétrica (τ − indicador de y < q) × (y − q). Para distribución continua usar CRPS marginal y, sobre el vector escalado por rangos intercuartílicos sólo del ajuste, puntuación de energía y diagnóstico variograma [13–16]. Predefinir una familia de contrastes distinta. La probabilidad de un movimiento geométrico queda separada de cualquier resultado de negociación.

**Extensión intraperiodo.** Si se propone una actualización en T+5, usar sólo barras cuya recepción esté acreditada a esa hora. Definir el objetivo nuevo en [T+5,T+30), con primera apertura de ese tramo y horizonte de 25 minutos. Comparar con un pronóstico emitido en C para esos mismos 25 minutos. Si no se acredita la disponibilidad puntual, registrar el retraso y redefinir el inicio antes del estudio. Versionar horizontes, particiones y multiplicidad propios. Prohibir que la actualización reescriba la predicción previa.
