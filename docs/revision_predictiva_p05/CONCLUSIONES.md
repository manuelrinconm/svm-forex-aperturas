# Dictamen sobre la predicción de aperturas del EUR/USD

**14 de diciembre de 2026 · P05.4 y P05.4B · Revisión independiente**  
[Índice](README.md) · [Informe completo](DICTAMEN_CIENTIFICO.pdf) · [Datos de la revisión](EVIDENCIAS/)

## Decisión científica

**B. Reformular el objetivo predictivo.** Cerrar P05 como piloto interno reproducible con resultados insuficientes para abrir P05.5. Proponer P06 como un estudio nuevo de la probabilidad conjunta de amplitud y retroceso acotado. Mantener las tres plazas y los primeros 30 minutos. El horizonte responde a la pregunta del proyecto. Su superioridad frente a otros horizontes no se ha demostrado.

La distinción decisiva es entre acertar la mediana en toda la población y ordenar bien una fracción de ella. Ambas preguntas son legítimas. La segunda se acerca más a la prioridad declarada. El piloto ofrece un contraste empírico útil. En Tokio, el quinto superior de M1 elevó 12,31 puntos porcentuales la frecuencia de amplitud frente al conjunto, pero redujo 1,35 puntos la del evento conjunto inequívoco. Son diferencias descriptivas con igual peso por año.

| Decisión | Alcance |
|---|---|
| Conservar | V2, ambas cotas de retroceso, V2.1 descriptiva, corte C, protocolo y resultados íntegros de P05 |
| Reformular | Estimar dos probabilidades anidadas y medir selección, abstención, calibración y estabilidad frente a una referencia fuerte |
| Detener | Apertura automática de P05.5, elección retrospectiva de Londres y búsqueda del mejor indicador entre 62 |
| Autorizar por separado | Diseño P06.0, piloto interno, evaluación posterior y eventual confirmación independiente |

**Conclusión sustantiva.** OHLC M1 BID permite formular y verificar una pregunta limitada sobre el recorrido. Los resultados disponibles no demuestran que permita anticipar de forma estable el subconjunto deseado. La diferencia entre posible e inequívoco procede de información intravela faltante. La incertidumbre estadística se añade a esa diferencia.

## Qué se reprodujo

La revisión comenzó en la guía P05. Se comparó el corte `f30719e` con `5037d64`. Sólo se había añadido la guía de continuidad. Se contrastaron los archivos de ejecución con sus resúmenes y se reprodujo exclusivamente el piloto permitido. El [inventario](INVENTARIO_EVIDENCIAS.md) conserva las huellas, los identificadores completos y las instrucciones.

| Unidad | Resultado | Interpretación |
|---|---:|---|
| Agenda 2016–2024 | 7.044 | Tres plazas, 2.348 fechas hábiles |
| Entrada previa / etiqueta | 7.019 / 7.014 | Disponibilidad teórica antes y después |
| Intersección | 7.013 | 1.558 de anclaje, 1.556 internas y 3.899 posteriores |
| Agenda interna | 1.566 | 522 fechas comunes, tres plazas |
| Emisiones / pares internos | 1.558 / 1.556 | Dos emisiones de Londres sin etiqueta |
| Configuraciones por emisión | 12 | Tres referencias simples y nueve variantes de regresión |
| Filas / ajustes / fallos | 18.696 / 162 / 0 | Una fila por configuración emitida |
| Pruebas originales | 17 de 17 | Preparación, piloto y simulación |
| Simulación | 120.000 réplicas | 3 longitudes × 2 lotes × 20.000, 42 contrastes compartidos |

El máximo cambio numérico de predicción en la réplica nativa fue 5,79 × 10⁻¹³. La salida de P05.4B con el CSV original coincidió byte a byte. Otra implementación reconstruyó las 126 potencias marginales por multiplicidades de fechas, y verificó los críticos y bandas de Wilson. Las diferencias minúsculas en flotantes impiden sustituir sin más el CSV original en el control de huella.

Se verificaron las claves, los cortes y las máscaras en derivados. No se reconstruyó el proveedor a partir de ticks ni se comprobó la recepción en vivo. Para 2020–2024 se verificó exclusivamente soporte y calendario en esta réplica, sin predicción ni pérdida externa.

## Qué calculó realmente P05

El ajuste de 2018 usa 2016–2017. El de 2019 añade 2018. B1 actualiza su historia a diario con resultados maduros. Por plaza y componente se compara la desviación absoluta respecto del vector V2.

| Modelo | Construcción | Pregunta |
|---|---|---|
| B0 | Mediana de 2016–2017, fija | Nivel inicial |
| B1 | Mediana expansiva hasta el día UTC anterior | Adaptación del nivel |
| B2 | Mediana por tercil de A30 del ajuste. Empates abajo. Con menos de 30, mediana global | Actividad por grupos |
| B3 | z = ln(1 + A30) y dos términos max(z − q, 0) con q en sus terciles | Curvatura de la actividad |
| M1 | B3 más R | ¿Aporta el cambio reciente de escala? |
| M2 | M1 más E30 y X30 | ¿Aporta la forma previa? |

Cada columna y respuesta se centra por su mediana y se divide por su rango intercuartílico de ajuste. Se omiten términos de escala nula. Una respuesta constante en su mitad central activa la mediana de reserva. Ningún término quedó excluido y no hubo sustituciones B2. Se reconstruyeron las transformaciones, los tres controles y todas las predicciones a partir de coeficientes.

La función es **media de |y − α − Xβ| + λ Σ β²** en escala transformada. La penalización excluye α. Para λ igual a cero identifica una regresión de mediana. Con penalización se acepta sesgo de regularización. Los tres valores 0, 0,01 y 0,1 se conservan. La potencia utiliza 0,01 fijo. La futura selección documentada minimiza MAE de cada componente truncado, antes del promedio de cotas, con igual peso por año y desempate hacia λ mayor. No se ejecutó esa selección para años externos.

## Optimización, proyección y fallos posibles

**Comprobación independiente.** Hubo 54 programas lineales sin penalizar y 108 regresiones penalizadas. En los primeros, la brecha original compara dos evaluaciones del objetivo primal. Se resolvió además el dual de esos mismos problemas, imponiendo X ampliada transpuesta por p igual a cero y valor absoluto de cada p a lo sumo 1/n. La mayor brecha recalculada fue 2,22 × 10⁻¹⁶.

En ADMM se reconstruyó el estado dual hasta la iteración archivada. Se impusieron suma de p igual a cero y la misma caja. El límite dual es −pᵀy − ||Xᵀp||²/(4λ), con X sin constante. La brecha máxima fue 9,980 × 10⁻⁷ frente al límite de 10⁻⁶. El máximo fue 2.225 iteraciones de 30.000. La mayor violación de factibilidad numérica fue inferior a 1,2 × 10⁻¹⁶. Véase [optimizador.csv](EVIDENCIAS/optimizador.csv).

**Proyección.** Diez magnitudes negativas se fijaron en cero. Las formas se recortan a [0,1] y si la inferior excede la superior ambas reciben su promedio. Ninguna forma necesitó recorte, pero hubo 2.249 cruces de 18.696 filas. M2 con λ fijo acumuló 313 de 1.558 (20,09 %). Proyectar puede empeorar el MAE de una cota. El promedio elimina cruces y puede ocultar la amplitud de la banda prevista. Conservar [las tres pérdidas](EVIDENCIAS/configuraciones.csv). La secuencia recortar y promediar no siempre es la proyección euclídea si hay valores fuera del soporte.

**Riesgos prevenibles.** El contador `ajustes_penalizados` incluye los 54 ajustes con λ cero. Un fallo en una componente retira la configuración completa y queda registrado. La rutina preliminar de potencia puede omitir pares ausentes. Un ensayo posterior debe invalidar el contraste incompleto, registrar el motivo y conservar su lugar en la familia. Verificar la procedencia por claves y huellas externas al manifiesto, en vez de confiar sólo en banderas de corte escritas como constantes.

## Efectos internos y exigencias de P05

| Plaza | MAE B3 | MAE M1 | Cambio favorable | 2018 | 2019 | D medio en pips |
|---|---:|---:|---:|---:|---:|---:|
| Tokio | 2,3671 | 2,3810 | −0,59 % | −1,18 % | +0,24 % | −0,0613 |
| Londres | 4,6275 | 4,4314 | +4,24 % | +3,37 % | +5,48 % | +0,1036 |
| Nueva York | 3,6231 | 3,6303 | −0,20 % | −0,36 % | +0,01 % | −0,0797 |

Para d, cada D diario es 0,98 veces el error absoluto de la referencia menos el de M1. Para cada u, D es el error de referencia menos el de M2 menos 0,005. Las comparaciones se emparejan y se promedian por año. Los 12 contrastes de d usan B0–B3. Los 30 de u añaden M1. El avance exige todas las referencias pertinentes. Los dos años internos no permiten verificar consistencia en cuatro de cinco años.

En forma, 11 de 30 mejoras brutas fueron positivas. El intervalo observado de mejoras fue [−0,004121, +0,001557]. Tras el margen todos los D fueron negativos, entre −0,009121 y −0,003443. Que algunos modelos reduzcan marginalmente el error es compatible con que ninguno alcance el margen. Una estimación negativa aislada tampoco prueba que el efecto verdadero sea nulo.

En d hubo 10 mejoras brutas de 12 y nueve diferencias positivas tras el margen. La mayoría se obtuvieron frente a controles simples. En Londres, la mejora media de magnitud frente a B3 supera el margen interno. Se desconoce su transferencia. Elegir Londres a posteriori eliminaría de la comparación los dos resultados adversos. Para revisar los controles restantes consúltense los [42 contrastes](EVIDENCIAS/contrastes.csv) y [84 desgloses por año](EVIDENCIAS/efectos_anuales.csv).

**Cinco conceptos distintos.** El efecto mide cuánto cambia una pérdida. La potencia es la probabilidad de detección bajo una alternativa. La significancia se refiere al nulo y al diseño. La predicción exige transferencia temporal. La utilidad económica requeriría datos y preguntas que quedan fuera del estudio.

## Potencia marginal y tamaño efectivo

Para cada año se usa la influencia ψ = I(D − media válida del año)/media(I), donde I representa el soporte en la agenda diaria. Con autocovarianzas divididas por el largo anual, Vₖ = γ₀ + 2 Σ (1 − j/(k + 1)) γⱼ para j de 1 a k. Se promedian las dos varianzas. La réplica usó sumas móviles con ceros en los bordes, algebraicamente equivalentes a Bartlett. El rezago principal es 9, con 4 y 19 de sensibilidad [25].

Con α = 0,05/42 unilateral, n requerido = techo de (z(1−α) + z(0,80))² V₉ / δ². Para d, δ es otro 2 % del MAE base sobre el margen. Para u es otro 0,005. La potencia se planeó para reducciones totales de 4 % y 0,010. Se trata de hipótesis de diseño. Las ganancias observadas nunca sustituyen a δ.

| Plaza | n requerido d frente a B0 / B1 / B2 / B3 | n equivalente frente a B3 | Reducción total detectable frente a B3 |
|---|---|---:|---:|
| Tokio | 4.640 / 3.415 / 2.619 / 404 | 517 | 3,11 % |
| Londres | 10.288 / 7.609 / 5.105 / 3.455 | 484 | 5,25 % |
| Nueva York | 3.376 / 2.662 / 914 / 74 | 772 | 2,48 % |

El equivalente 522 V₀/V₉ expresa varianza relativa frente a fechas independientes, y puede exceder 522 con anticorrelación. No crea eventos. La última columna suma el margen al efecto adicional detectable con 1.305 fechas. Depende de dos años y del modelo fijo. Las desviaciones de largo plazo M1 frente a B3 fueron 0,245, 1,402 y 0,160 pips. En Londres, frente a B0 llegaron a 2,508 pips.

**Diagnóstico F.** Pocas fechas para la variabilidad emparejada y la exigencia simultánea explican la falta de potencia de d. La debilidad de los efectos observados afecta la plausibilidad del éxito, sin entrar como señal en la simulación centrada. La redundancia hace conservadora la corrección marginal.

## Qué significa superar la puerta estadística

Cada año sintético escoge 2018 o 2019 con igual probabilidad. Se remuestrean bloques circulares de agenda dentro del año fuente, con el mismo índice para las tres plazas y todos los contrastes. Se conservan máscaras, se trunca el último bloque y se divide por pares válidos de cada año. Los tamaños son 262, 261, 260, 260 y 262. Se promedian las cinco medias. PCG64 usa semilla 4205 + L y lotes de 128.

| Escenario | Tokio d / u | Londres d / u | Nueva York d / u | Total ≥ 80 % |
|---|---:|---:|---:|---:|
| HAC9 | 1 / 10 | 0 / 10 | 2 / 10 | 33 de 42 |
| Bloques de 5 | 1 / 10 | 0 / 10 | 2 / 10 | 33 de 42 |
| Bloques de 10 | 1 / 10 | 0 / 10 | 2 / 10 | 33 de 42 |
| Bloques de 20 | 1 / 8 | 0 / 10 | 2 / 10 | 31 de 42 |

En L = 20 fallan ambas u de Tokio frente a B1, con 78,28 % y 72,54 %. En L = 10, frente a B3 la potencia de d es 99,925 %, 29,05 % y 100 % empírico. Una alta potencia para un efecto hipotético coexiste con la pérdida observada en Tokio y Nueva York. El valor 100 % indica que las 20.000 réplicas lo excedieron.

El cuantil superior empírico unilateral se fijó con 20.000 réplicas del nulo. Sólo 23 lo superan en el propio lote. El 0,115 % resulta casi mecánico. En el segundo lote sin desplazar, con L = 10, las tasas fueron 0,070–0,215 %. En Londres d frente a B3, variar el crítico entre los estadísticos de orden 19.966 y 19.986 mueve la potencia de 22,03 % a 33,00 %. Es una sensibilidad del cuantil por aproximación binomial continua. Wilson mide sólo la proporción condicionada al crítico. Ninguna banda capta la incertidumbre sobre regímenes futuros.

## Dependencia y probabilidad de cumplir varias condiciones

**Diagnóstico adicional posterior a P05.4B.** Con los mismos índices y desplazando simultáneamente los 42 contrastes por sus δ de diseño, se contó en cuántas réplicas se cumplen todas las comparaciones indicadas. Para Holm se ordenaron las colas empíricas del primer lote con corrección de una unidad y se aplicó el procedimiento secuencial al segundo. Se trata de un escenario de sensibilidad bajo una alternativa completa, sin la exigencia anual de consistencia.

| Plaza, L = 10 | Las 4 de d | Las 10 de u | Las 14, Bonferroni | Las 14, Holm |
|---|---:|---:|---:|---:|
| Tokio | 14,09 % | 84,06 % | 12,66 % | 38,40 % |
| Londres | 3,04 % | 100 % | 3,04 % | 19,67 % |
| Nueva York | 20,15 % | 98,21 % | 19,96 % | 50,58 % |

Las tres primeras columnas aplican umbrales Bonferroni. P05 planea con Bonferroni y contempla Holm para la fase de contraste. La cifra marginal original permanece intacta. La tabla agrega una pregunta más exigente. Todas las mejoras simultáneas impuestas a pérdidas pueden carecer de una representación exacta en un único modelo de precios y pronósticos. No son probabilidades de éxito del proyecto.

Las correlaciones entre influencias diarias de las dos cotas frente a una misma base van de 0,891 a 0,985. Para la matriz de correlación R de cada plaza, (tr R)²/tr(R²) es 2,13, 2,95 y 2,89 sobre 14 dimensiones. Mide concentración espectral contemporánea. No autoriza reducir la familia a tres pruebas. Las dos cotas comparten precio final y gran parte del recorrido. Las referencias comparadas comparten candidato.

Las simulaciones condicionan a pronósticos y a años centrados. Omiten cambios persistentes de media entre años, incertidumbre de elegir λ y costes de adaptación. Los dos años no permiten asegurar que un bloque de diez fechas sea óptimo. [Resultados completos](EVIDENCIAS/conjuncion.csv) · [Simulación marginal](EVIDENCIAS/montecarlo.csv).

## ¿Ordenan bien las predicciones disponibles?

**Análisis exploratorio posterior.** Se tomó la construcción conjunta sugerida en P04, fijando por plaza a en el cuantil 2/3 de d y b en la mediana de m superior entre d positivos. Sólo se usaron pares de 2016–2017 con 60 minutos previos. El corte de amplitud es inclusivo. Una apertura inequívoca satisface d ≥ a y m superior ≤ b. Una posible satisface d ≥ a y m inferior ≤ b. Toda inequívoca es posible. El término «inequívoca» sólo alude al orden intravela bajo V2.

| Plaza | Año | Pares | Amplias | Inequívocas / posibles | Frecuencia inequívoca | Quinto M1 | Quinto B3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tokio | 2018 | 260 | 76 | 42 / 44 | 16,15 % | 9,62 % | 9,62 % |
| Tokio | 2019 | 260 | 30 | 20 / 21 | 7,69 % | 11,54 % | 10,26 % |
| Londres | 2018 | 259 | 83 | 46 / 51 | 17,76 % | 9,62 % | 9,80 % |
| Londres | 2019 | 259 | 37 | 26 / 32 | 10,04 % | 11,54 % | 11,54 % |
| Nueva York | 2018 | 259 | 87 | 45 / 51 | 17,37 % | 11,58 % | 11,58 % |
| Nueva York | 2019 | 259 | 45 | 32 / 33 | 12,36 % | 11,58 % | 11,58 % |

En 1.556 pares hubo 358 aperturas amplias, 211 inequívocas y 232 posibles. Las 21 ambiguas representan 1,35 % de los pares y 9,05 % de las posibles. La proporción inequívoca bajó de 133/778 en 2018 a 78/778 en 2019. Esa variación afecta incluso a un pronóstico bien ordenado.

El quinto superior se forma sobre emisiones de cada plaza y año ordenadas por d pronosticada con λ = 0,01. Se reparte el empate en el límite y sólo al puntuar se retiran etiquetas faltantes. Conocer todo el año convierte el quinto en diagnóstico retrospectivo. Se publican también A30, M2 para d y M2 para u inferior, sin escoger el mejor.

## Qué se gana al seleccionar por magnitud

Diferencias en puntos porcentuales, con igual peso por año. Los corchetes son percentiles 2,5 y 97,5 de 5.000 remuestras circulares de diez fechas en cada año, manteniendo las plazas juntas y recalculando el quinto. Pronósticos y anclas 2016–2017 fijos. Estas bandas exploratorias no corrigen multiplicidad ni incertidumbre de entrenamiento.

| Plaza | Amplias, M1 frente a todas | Inequívocas, M1 frente a todas | Inequívocas, M1 frente a B3 |
|---|---:|---:|---:|
| Tokio | +12,31 [3,08 a 21,27] | −1,35 [−6,59 a 5,17] | +0,64 [−4,04 a 4,63] |
| Londres | +0,87 [−6,01 a 8,41] | −3,32 [−8,64 a 2,26] | −0,09 [−5,29 a 5,95] |
| Nueva York | +5,21 [−3,26 a 13,60] | −3,28 [−7,97 a 3,45] | 0,00 [−3,64 a 3,50] |

Las bandas del evento inequívoco incluyen cero para L de 5, 10 y 20. El AUC anual de M1 para ese evento varía de 0,434 a 0,651. B3 y A30 seleccionaron exactamente los mismos quintos. M1 conservó entre 55,77 % y 99,23 % de la masa normalizada de B3 según plaza y año. La incertidumbre intravela compartida se evalúa con pesos de diferencia por evento en [ordenacion_vs_B3.csv](EVIDENCIAS/ordenacion_vs_B3.csv).

**Trasladar el corte cambia la respuesta.** Con el percentil 80 de predicción de cada método en 2018 y comparación estricta en 2019, M1 superó el corte en 6/260, 2/260 y 4/259 emisiones. B3 lo hizo en 7/260, 0/260 y 5/259. En Londres la precisión de B3 queda indefinida. Cambiaron tanto la escala de los años como los ajustes. Este ejercicio no identifica la causa. Un umbral histórico global no preserva por sí solo la cobertura.

**Recomendación.** Un piloto de probabilidades conjuntas merece una prueba limitada. Esta evidencia impide presentar las medianas existentes como filtro demostrado. La nueva hipótesis puede fracasar. [Protocolo y reglas de parada](PROTOCOLO_PROPUESTO.md).
