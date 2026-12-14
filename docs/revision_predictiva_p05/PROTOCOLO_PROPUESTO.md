# P06 · Probabilidad de una apertura amplia con retroceso acotado

**Propuesta posterior a la revisión de P05. Pendiente de ratificación y sin entrenamiento.**  
[Índice](README.md) · [Resultados que motivan el cambio](CONCLUSIONES.md) · [Variables](VARIABLES_Y_DATOS.md)

## La pregunta que debe responder el próximo ensayo

En cada plaza, antes de la apertura, ¿añaden la eficiencia y la posición del cierre previos capacidad para seleccionar aperturas de desplazamiento suficiente y retroceso limitado, frente al mejor control de actividad predefinido y frente al conjunto de aperturas, con una fracción de selección planificada y pronósticos probabilísticos defendibles?

**Cambio frente a P04.** Exigir primero una reducción de MAE de d es razonable si el objetivo es la mediana. Convertirlo en condición necesaria para la probabilidad conjunta descartaría alternativas válidas [13–16]. Supónganse dos contextos. En ambos, d vale 3 con probabilidad 0,60 y 10 con 0,40. Si d es 3, m vale 3 en ambos. Si d es 10, m vale 2 en uno y 8 en el otro, sin ambigüedad. Ambos tienen mediana d = 3 y mediana u = 0,5. Con a = 8 y b = 5, la frecuencia conjunta es 0,40 frente a cero. El ejemplo demuestra una posibilidad lógica. Los datos pueden carecer de esa información.

**Una hipótesis por plaza.** El modelo ampliado debe enriquecer el subconjunto respecto al control de actividad y a todas las emisiones puntuables. Debe mejorar además la pérdida de probabilidad sobre todas las fechas respecto a actividad y prevalencia. Son requisitos simultáneos. La hipótesis sobre geometría se abandona si un control suficiente deja sin margen plausible al candidato.

**Resultado de la investigación.** Una diferencia en frecuencia observada, una estimación probabilística y una incertidumbre. Ninguna de las tres mide rentabilidad ni probabilidad de una operación ganadora. V2 sigue siendo el instrumento de medición. P06 define una función de sus resultados y conserva el vector completo para auditoría.

## Evento de interés y ambigüedad de trayectoria

Sea T la apertura y d = 10.000 × |Cierre final − Apertura inicial| en [T,T+30 min). Para d positivo se orienta el camino por el signo final. En cada orden admisible se mide el máximo descenso desde un máximo anterior. V2 ya entrega m_inf y m_sup en pips, así como u_inf = d/(d + m_sup) y u_sup = d/(d + m_inf). Para d = 0, ambas u son cero y ambas m quedan indefinidas. Nunca se usa el signo para predecir.

Para auditar las cotas cuando las barras estén autorizadas, orientar y expresar en pips respecto al origen la apertura Aᵢ, el cierre Zᵢ y los extremos superior Uᵢ e inferior Bᵢ. Sea Kᵢ el máximo de cero y los U de las barras estrictamente anteriores. El algoritmo V2 toma m_inf como el máximo de cero y de todos los valores Kᵢ − Bᵢ, Aᵢ − Bᵢ y Uᵢ − Zᵢ. Luego m_sup = max(m_inf, maxᵢ(Uᵢ − Bᵢ)). El orden de extremos dentro de un minuto explica la diferencia. En esta revisión se usaron las cotas publicadas.

Fijar sobre pares válidos de 2016–2017 por plaza a = Q₂/₃(d) y b = mediana(m_sup dado d > 0), con interpolación lineal en (n − 1)q. Congelar valores en precisión completa y huella. Es la convención de P04 con anclaje fijo, que preserva significado en pips entre años y evita escoger el corte más favorable del piloto.

| Plaza | Pares de referencia | a en pips | b en pips | Piso de u_inf en el evento inequívoco |
|---|---:|---:|---:|---:|
| Tokio | 520 | 5,5 | 4,6 | 0,545 |
| Londres | 519 | 10 | 8,5 | 0,541 |
| Nueva York | 519 | 7,533333… | 7,7 | 0,495 |

**Y_inf = 1{d ≥ a y m_sup ≤ b}. Y_sup = 1{d ≥ a y m_inf ≤ b}.** Si d = 0, asignar (0,0) antes de consultar m. Si falta una vela posterior o hay inconsistencia, resultado ausente o inválido con causa. Estados (1,1) inequívoco, (0,1) ambiguo y (0,0) descartado bajo la convención. (1,0) es un error.

Así se exige u_inf ≥ a/(a + b) para el evento inequívoco. La cota absoluta evita premiar recorridos de gran retroceso a escala alta. También penaliza grandes recorridos con una proporción aceptable. La definición no impone suavidad, continuidad ni excelencia natural. El piso inferior a 0,5 en Nueva York muestra por qué «relativamente reducido» requiere especificar una referencia. No ajustar por plaza a posteriori.

## Alternativas de objetivo y orden de prioridad

| Línea | Qué permite | Decisión científica |
|---|---|---|
| A. Medianas continuas | Errores en pips y forma interpretables | Retener P05 como comparación histórica. El MAE puede omitir información de colas |
| B. Probabilidad | Estimar frecuencia condicional de un resultado verificable | Principal. Dos indicadores anidados y reglas propias [14, 24] |
| C. Extremos | Concentrarse en sucesos muy raros | Aplazar. El tercil conjunto no es una cola asintótica. Un 1 % daría unas cinco observaciones por plaza en dos años |
| D. Selectiva | Abstenerse cuando el orden relativo es bajo | Principal junto con B. Medir cobertura, estabilidad y riesgo de selección [17] |
| E. Ordenación | Comparar cuáles tienen mayor probabilidad | Usar orden de probabilidad, AP y precisión a cobertura prevista. Un orden perfecto no calibra [18–20] |
| F. Cuantiles | Captar cambios de cola sin desplazar la mediana | Secundaria. Pérdida (τ − 1{y < q})(y − q), τ = 0,90 de P04. Los cuantiles marginales no identifican el conjunto [21] |
| G. Conjunta | Captar dependencia de d y m | Principal en forma de evento. Aplazar distribución multivariante completa por soporte y masa en cero |
| H. Actualización | Medir información de las primeras velas | Estudio separado del tramo restante, sólo con permiso |

**Recomendación B + G + D + E en una sola comparación.** Ajustar directamente la frecuencia del evento conjunto. No multiplicar probabilidades marginales. Para el evento subyacente compatible con el OHLC se tiene P(Y_inf = 1 dado X) ≤ P(evento dado X) ≤ P(Y_sup = 1 dado X). Las predicciones de sus extremos están sujetas a error de estimación [23].

Si el objetivo cambiara a calidad relativa sin límite absoluto, correspondería estudiar d ≥ a y m/d ≤ r con r fijado antes del nuevo experimento. Esa pregunta permitiría retrocesos absolutos crecientes. No añadirla como otro camino para aprobar P06.

## Modelos que competirían en P06

Por plaza y para cada indicador, usar la misma máscara de emisión y los mismos años. Entrenar por separado, sin sobremuestreo, sin pesos de clase ni selección de atributos. Los nombres siguientes pertenecen sólo a P06.

| Código | Especificación | Función |
|---|---|---|
| P0 | (positivos + 0,5)/(pares + 1) del ajuste previo por plaza | Prevalencia de referencia. Suavizado de Jeffreys |
| P1 | Misma frecuencia por tercil de A30, empates abajo y retorno a P0 con menos de 30 pares | Control de escala discreto, descriptivo |
| P2 | Logística L2 con z = ln(1 + A30), dos bisagras en sus terciles de ajuste y R | Control principal de actividad, incluye compresión |
| P3 | Misma logística que P2 más E30 y X30 | Único candidato. Aporte conjunto de la geometría |

Para cada término, restar mediana y dividir por IQR del ajuste. Eliminar IQR cero y registrar. Con η = α + Xβ, minimizar la media de logaddexp(0,η) − yη, más λ||β||². Intercepto libre. Fijar λ = 0,01 para este piloto, sin búsqueda, por continuidad de escala de penalización con la especificación fija. Es una decisión de diseño. La pérdida cambió y el mismo número no reproduce la contracción de P05. Equivale a una desviación previa 1/√(2nλ) sobre β bajo interpretación gaussiana. Usar la fórmula explícita para evitar confundir λ con C de una biblioteca.

Resolver en doble precisión por L-BFGS y gradiente analítico, inicio en logit de P0 y pendientes nulas. Exigir convergencia, finitud y norma máxima del gradiente ≤ 10⁻⁷, límite 5.000 iteraciones. Si falta una clase o falla el ajuste, conservar la fila y declarar inválida la comparación correspondiente. No sustituir el modelo por otro.

Emitir p_inf y p_sup con sigmoide estable. Conservar ambas salidas crudas. Mantener p_inf intacta y elevar p_sup a max(p_inf,p_sup) para coherencia. Documentar cruces y Brier antes y después. Es una decisión asimétrica porque el objetivo primario es el límite inferior observable. Si los cruces son sistemáticos, revisar la especificación antes de afirmar calibración de la banda.

## Cómo seleccionar con información disponible a tiempo

**Presupuesto propuesto pendiente de ratificar.** Seleccionar alrededor de una de cada cinco aperturas emitidas por plaza. Equivale a unas 52 fechas por año para una agenda completa. Se usa para que el estudio mida una carga de revisión concreta. La fracción procede del diagnóstico de quintiles, sin buscar su óptimo. Si el propietario necesita otra capacidad debe fijarla antes de cualquier entrenamiento y recalcular la potencia.

Cada método mantiene por plaza las últimas 60 emisiones estrictamente anteriores con predicciones generadas fuera de su ajuste. Se guardan también cuando luego falte etiqueta. La longitud aproxima un trimestre de aperturas y da unas 12 observaciones de cola. Es una convención de memoria corta que puede fallar si cambia la escala o al reajustar anualmente. Conservar el historial entre años. Nunca volver a puntuar la historia con el nuevo modelo.

**Regla temporal.** Ordenar por el par (p_inf, desempate). Desempate reproducible mediante SHA-256 de la cadena UTF-8 `P06-v1|plaza|T_UTC`, T en ISO 8601 con sufijo Z y segundos, orden lexicográfico del digest hexadecimal. Misma clave para todos los métodos. Si menos de 12 de las 60 claves previas superan a la actual, marcar selección. Añadir la emisión después de decidir. Bajo intercambiabilidad continua seleccionaría 12/61, cerca del 20 %. La dependencia y el reajuste pueden alterar la cuota real. Una probabilidad baja puede ocupar un lugar alto en un periodo pobre. Comunicar sólo prioridad relativa.

Las primeras 60 emisiones de 2018 por plaza son calentamiento para selección. Se incluyen en el diagnóstico global de probabilidad del piloto. Registrar por separado agenda sin datos, emisión en calentamiento, abstención voluntaria, selección y ausencia posterior de resultado. Prohibido reconstruir el quinto anual como mecanismo prospectivo.

**Comparabilidad propuesta.** Exigir que ambos métodos seleccionen entre 15 % y 25 % de las emisiones elegibles de cada año y que difieran como máximo en dos puntos porcentuales anuales. Son tolerancias de capacidad a ratificar, unas 13 fechas respecto al objetivo y unas 5 de diferencia por año. Si los presupuestos divergen, describir ambas coberturas y declarar inconclusa la comparación. No corregir con un corte retrospectivo.

## Métricas, identificación y pérdidas

Para plaza y año, I identifica emisiones comunes puntuables, S la selección determinada antes del resultado y Y la etiqueta inequívoca. Calcular frecuencia π = Σ IY/Σ I, precisión PPV = Σ ISY/Σ IS, sensibilidad = Σ ISY/Σ IY y cobertura sobre emisiones = Σ S/Σ emitidas fuera de calentamiento. Informar cobertura sobre agenda y soporte posterior entre seleccionadas. Denominador nulo produce indefinición. El promedio de años pesa cada año por igual. Publicar también el agregado por evento.

**Cuatro condiciones de la misma afirmación por plaza.** G₁ = PPV(P3) − PPV(P2). G₂ = PPV(P3) − π. G₃ = BS(P2) − BS(P3). G₄ = BS(P0) − BS(P3). BS es la media de (p_inf − Y_inf)² en todas las emisiones puntuables, incluidas las abstenciones. G₁ distingue geometría de actividad y G₂ evita premiar al menos malo. G₃ y G₄ impiden declarar probabilidades superiores con una clasificación afortunada. Medir Brier también para Y_sup, junto con pérdida logarítmica, precisión media por escalones de empates, curva precisión–sensibilidad y AUC [14, 19, 24].

**Ambigüedad compartida.** Para comparar dos selecciones formar wᵢ = IᵢS₃ᵢ/ΣIS₃ − IᵢS₂ᵢ/ΣIS₂. Para comparar con todas, el segundo término es Iᵢ/ΣI. El mínimo compatible es Σ min(wᵢY_inf, wᵢY_sup). El máximo usa max. Recalcular por año. El mismo resultado desconocido debe valer para ambos métodos. Para etiquetas ausentes repetir en todas las emisiones, renormalizar los pesos y permitir [0,1] en las faltantes. No imputar negativos.

**Alcance.** Las cotas anteriores son límites de identificación para una muestra fija. La inferencia primaria corresponde al evento observable Y_inf. Si el límite adverso del contraste latente no es positivo, no generalizar al movimiento intravela. Evitar el remuestreo ordinario del mínimo no suave como si fuera un estimador lineal. No tratar el punto medio de las probabilidades como verdad.

## Calibración, estabilidad y validación temporal

Evaluar por plaza y año la media prevista frente a la observada, relación entre casos observados y esperados, Brier y pérdida logarítmica. Por grupo de selección y abstención, mostrar n, positivos, probabilidad media y frecuencia observada con bandas por bloques. Resumir también intercepto y pendiente de calibración sobre logit fuera de ajuste cuando estén identificados. Un intercepto próximo a 0 y pendiente próxima a 1 son referencias. Diagramas de fiabilidad con incertidumbre y pocos grupos definidos en el ajuste [20, 22]. No recalibrar en los mismos años puntuados.

**Criterio para publicar probabilidades absolutas.** Exigir en P3 que los intervalos simultáneos de discrepancia media p − Y se encuentren dentro de ±Δ tanto para seleccionadas como para abstenciones, por plaza y extremo. Es una exigencia de equivalencia vinculada a la mejora mínima que se desea distinguir. Usar límites de dos colas con Bonferroni para 12 discrepancias, agregadas con igual peso anual. Si falla, sólo podrá considerarse la prioridad relativa si pasa su propia puerta. Esta condición por grupos no demuestra calibración puntual.

| Etapa propuesta | Ajuste previo | Aplicación y límites |
|---|---|---|
| Anclaje | 2016–2017 | Congelar a, b y definiciones, conocidos por la revisión |
| Piloto | 2016–2017 y después 2016–2018 | 2018 y 2019. Desarrollo ya observado. Requiere permiso para entrenar |
| Evaluación futura de desarrollo | 2016 hasta año anterior | Un bloque anual cada vez en 2020–2024, sólo tras potencia y autorización nueva |
| Confirmación | Versión y tamaño fijados antes de observar | Tramo genuinamente nuevo con permiso independiente |

Agrupar plazas por fecha UTC de T. Purgar la fecha entera del ajuste si alguna barra de entrada o etiqueta se comparte con la evaluación. Verificar que cada etiqueta usada haya madurado antes del corte. Ajustes y escalas congelados durante el año. La cola de emisiones avanza sin etiquetas. Comparar por año, plaza, lunes de Tokio, desfase horario y régimen de A30 con límites previos. No escoger el estrato ganador ni extraer aprendizajes del año siguiente para el anterior.

## Inferencia, márgenes y multiplicidad

**Decisión pendiente del propietario.** Proponer Δ = 0,05 de precisión absoluta en G₁ y G₂. Significa al menos una apertura inequívoca adicional por cada veinte examinadas, unas trece al cabo de cinco años con la cuota propuesta. Este presupuesto de investigación requiere justificación por capacidad y valor de revisión. No se deriva de costes de negociación ni de un umbral natural. Para Brier se exige superioridad estricta sobre cero en G₃ y G₄. Los márgenes de P05 continúan intactos y se refieren a otras magnitudes.

Calcular θ = (G₁ − Δ, G₂ − Δ, G₃, G₄) usando medias anuales. Para cada componente contrastar media ≤ 0 frente a > 0. Usar remuestreo circular de fechas de agenda dentro de año con todas las plazas, métodos, máscaras y selecciones ya emitidas juntas. Volver a calcular todos los cocientes. Longitud 10 con 5 y 20 de sensibilidad. PCG64 con semilla 60600 + L y B = 49.999. El valor p unilateral es (1 + número de θ* − θ ≥ θ)/(B + 1). Reportar límites básicos puntuales y simultáneos sobre 12 componentes con Bonferroni. El procedimiento es aproximado y condicionado a los pronósticos [25–28, 33].

**Una única afirmación conjuntiva por plaza.** Su nulo es la unión de los cuatro incumplimientos. Exigir los cuatro mediante p_plaza = máximo de sus cuatro valores p. Aplicar Holm al 5 % entre las tres plazas [29–30]. Un componente inviable recibe p = 1. La construcción sólo protege la afirmación completa. Si se quieren declarar victorias aisladas se necesita una familia explícita más amplia. No aplicar esta lógica retrospectivamente a P05.

La historia móvil de 60 emisiones induce dependencia más allá de diez días. Incluir L = 60 y sensibilidad de series anuales completas en la evaluación de potencia. Si el tamaño, el signo o la precisión resultan frágiles, detener la inferencia y ampliar la historia futura con permiso. La remuestra de predicciones fijas omite incertidumbre de ajuste. Exigir una simulación de todo el procedimiento antes de validar el diseño.

## Potencia del nuevo estudio antes de abrir años posteriores

**Cálculo orientativo, sin entrenar.** Con 1.305 fechas completas por plaza y cobertura del 20 % habría unas 261 seleccionadas. Usando sólo como escenario la frecuencia interna 211/1.556, el semiancho normal del 95 % para una proporción independiente es 4,15 puntos. Para dos selecciones de tamaño k, fracción común r y misma frecuencia p, la desviación idealizada de la diferencia es √[2p(1−p)(1−r)/k]. Con α = 0,05/3 y potencia 80 %, multiplicar por z(1−α) + z(0,80).

| Coincidencia de selecciones | Efecto adicional detectable | Mejora total sobre el margen propuesto |
|---|---:|---:|
| 0 % | 8,90 puntos | 13,90 puntos |
| 50 % | 6,29 puntos | 11,29 puntos |
| 90 % | 2,81 puntos | 7,81 puntos |

La diferencia máxima posible con coberturas iguales es 1 − r. Si r ≥ 0,95 no se puede superar estrictamente Δ = 0,05. Un solapamiento alto reduce varianza y margen de mejora simultáneamente. Esta restricción se debe verificar antes de presupuestar simulaciones. El cálculo no sustituye la potencia del conjunto de requisitos.

**Plan posterior con permiso.** Publicar primero los pronósticos internos de P2 y P3 y registrar soporte, coincidencias y dependencia. Evaluar como escenario de planificación una mejora total de 10 puntos en ambas precisiones, el doble del mínimo, y reducción de Brier de 0,0025 frente a cada control. Esta última es la escala cuadrática de una diferencia de cinco puntos, no una equivalencia necesaria entre precisión y Brier. Especificar antes del ajuste qué escenario se considera plausible. Una puerta que sólo se supera con alternativas inverosímiles no habilita el ensayo.

Evaluar alternativas vecinas de 5, 7,5 y 10 puntos, cambios de prevalencia como entre los dos años internos y escala de 0,5 a 1,5 veces la dependencia estimada cuando el generador lo admita. Los escenarios secundarios diagnostican fragilidad. No se podrá elegir el que dé mayor potencia tras ejecutarlos.

## Simulación y criterios de parada

**Dos niveles de validación futura.** Primero remuestrear conjuntamente vectores de numeradores y denominadores diarios internos, con selección y máscaras. Centrar las influencias de los cuatro contrastes en cada año. Estimar la probabilidad de pasar la puerta completa bajo desplazamientos hipotéticos y correlación observada. Esta aproximación condicionada sólo sirve para descartar diseños inviables.

Después simular historias completas con bloques de fechas de desarrollo, incluyendo X, máscaras, plazas y estados (0,0), (0,1), (1,1). Conservar el anclaje fijo. Generar Y_inf con una logística de actividad y el término de geometría multiplicado por un factor registrado. Para Y_inf = 0, generar ambigüedad con la frecuencia condicional previa entre esos casos. Compartir choques de fecha entre plazas por remuestreo conjunto de residuos uniformizados con aleatorización dentro del intervalo de cada clase. Comprobar reproducción de frecuencias, correlaciones, transiciones, ceros y coberturas. Repetir con ambigüedad concentrada en alta actividad.

Ejecutar desde cero el ajuste anual, cola de 60, abstención, puntuación y Holm en cada réplica. Calibrar los escenarios en un lote sintético independiente. Declarar los efectos realmente alcanzados, sin exigir por construcción cuatro mejoras incompatibles. Cubrir nulo global, nulos parciales cerca de cada frontera y señales heterogéneas por plaza. Si faltan escenarios coherentes o regímenes plausibles, clasificar la potencia como desconocida. No utilizar datos de años posteriores para mejorarla.

Plan de precisión [32]. Separar semillas de generación, calibración y contraste. Dimensionar el lote para semiancho Monte Carlo de hasta un punto porcentual cerca del 80 % y medio punto cerca del 5 %. Empezar con 10.000 réplicas por escenario y presupuesto de cómputo auditado. Para el procedimiento anidado validar una aproximación rápida contra el remuestreo íntegro en un subconjunto fijado previamente. Si no se puede certificar su precisión, no aprobar por esa aproximación.

**Puerta.** En las tres plazas exigir límite inferior Wilson del 95 % de potencia conjunta por plaza ≥ 80 % en la alternativa principal y error familiar simulado compatible con 5 % en los nulos. Exigir estimación ≤ 5 % y límite superior ≤ 5,5 % como tolerancia de simulación. Reportar potencia de las tres plazas a la vez y de calibración separadamente. Sin soporte o potencia suficiente, cerrar como inviable con el tamaño actual.

## Criterios para decidir y contrato de implementación

**Integridad previa.** Al menos 200 pares y 90 % de la agenda por plaza y año, y 80 % en cada estrato de lunes de Tokio por horario neoyorquino, conforme a P04. Cero claves duplicadas, fugas o cambios al mutar el futuro. Si falta soporte, si un denominador queda vacío o si una comparación es inválida, no sustituirla. Guardar causa y estado inconcluso.

**Avance exploratorio por plaza.** Exigir presupuesto y potencia previamente aprobados, cuatro θ positivos, Holm ≤ 0,05, mejoras brutas positivas en al menos cuatro de cinco años para cada requisito y signo favorable bajo las sensibilidades. Comunicar resultados de las tres plazas. El éxito aislado de una plaza sólo permite una hipótesis local posterior. Para afirmar una ventaja transversal exigir las tres. La autorización para comunicar probabilidades exige además el diagnóstico de equivalencia. Cualquier afirmación sobre el evento latente requiere que los límites adversos de frecuencia también sean favorables.

**Descarte.** Si el límite superior simultáneo de una θ requerida es ≤ 0, o si la coincidencia impide matemáticamente superar el margen, abandonar esa especificación. Un resultado intermedio es inconcluso. No iniciar una búsqueda de umbrales, variables o ventanas en los mismos años. Si la actividad supera a la prevalencia y la geometría falla, registrar P2 como referencia para otro estudio. No ascenderlo a ganador mediante una prueba secundaria.

### Pseudocódigo para una futura implementación en Python

```python
anclas = fijar_cuantiles(pares_2016_2017, por="plaza")
historia = colas_vacias(maxlen=60)
for anio in pliegues_autorizados:
    ajuste = purgar_y_verificar_madurez(pasado(anio), agenda(anio))
    modelos = ajustar_por_plaza(ajuste, anclas, penalizacion=0.01)
    for t in agenda_utc_ordenada(anio):
        x = entrada_al_corte(t)
        if not x.completa:
            registrar_ausencia(t)
            continue
        p = predecir_y_ordenar_cotas(modelos, x)
        s = decidir_con_historia_previa(p, historia, t)
        sellar_emision(t, x, p, s)
        actualizar_colas(historia, p, t)
    puntuar_despues_del_sellado(anio, anclas)
```

El pseudocódigo describe tareas futuras. La auditoría publicada no incluye un entrenador de P06.
