# Variables, fuentes y modelos que merece la pena investigar

[Índice](README.md) · [Protocolo](PROTOCOLO_PROPUESTO.md) · [Dependencias del piloto](EVIDENCIAS/dependencias.csv)

## Qué información existe al emitir el pronóstico

**Contrato temporal.** Definir T en Asia/Tokyo 09:00, Europe/London 08:00 o America/New_York 08:00 mediante calendario IANA. Conservar fecha local y agrupar por fecha UTC de T. C = T − 1 minuto. Tomar sólo barras iniciadas en [C − h,C) para h = 30 o 60, con última apertura de barra en T − 2. En Tokio C puede pertenecer al día UTC anterior. Nunca cortar tablas de entradas por fecha civil sin reconstruir este intervalo.

**Fuente de las cuatro entradas.** EUR/USD, BID, M1, derivados P01. Un pip vale 0,0001 y la unidad de precio original es la décima de pip. Las cuatro se consideran disponibles al cierre teórico de la última barra sólo bajo el supuesto retrospectivo aprobado. Una vela que cierra en C puede llegar después. Para uso con recepción real exigir cierre y recepción final ≤ C. Una demora obliga a abstención o nueva definición de ventana, versionada y validada.

La coincidencia comunicada de 2.520/2.520 OHLC en tres fechas de nueve favorece el sello de inicio en esos días. Las tres corresponden a UTC+2 y no separan Helsinki de UTC+2 fijo. El resultado original era parcial. No se volvió a consultar al proveedor. El contraste estival y la recepción efectiva siguen pendientes. Registrar versión de tzdata, regla de conversión, sello original, offset, duplicados, huecos, cambios de horario y reapertura semanal.

**Elegibilidad.** Exigir 60 barras previas consecutivas válidas sin usar el campo retrospectivo `elegible` de P01. La ausencia de etiqueta posterior nunca suprime una emisión anterior. Conservar 30 minutos como diagnóstico de cobertura. Requerir 120 minutos altera la población, especialmente los lunes de Tokio en invierno neoyorquino. P04 reunió 6.595 casos comunes para 62 columnas. P05 tiene 7.013 pares con cuatro variables. Las diferencias entre cohortes no miden una mejora del método.

## Diccionario mínimo de entradas

En cada ventana definir x₀ como la primera apertura, xᵢ como el cierre i y rᵢ = xᵢ − xᵢ₋₁ en pips. Hᵢ y Lᵢ son máximo y mínimo de cada minuto. H* y L* son los extremos globales. Las variables se calculan al corte, sin signo posterior. Su fundamento es indirecto [1–8, 10, 38]. La contribución incremental siempre es una hipótesis.

| Entrada y ventana | Definición y campo P01 | Información que podría aportar | Redundancia, sobreajuste y comprobación |
|---|---|---|---|
| A30, últimos 30 min | Aₕ = Σ(Hᵢ − Lᵢ)/h. Usar `pre30_rango_vela_medio_pips` | Actividad local y persistencia de escala. Puede aumentar d y m a la vez | Alta relación con otras escalas. Evitar decenas de periodos. P1 frente a P0 como descripción y P2 como control |
| R, últimos 30 y 60 min | ln[(A30 + 0,1)/(A60 + 0,1)]. A60 en `pre60_rango_vela_medio_pips` | Compresión o expansión dentro de la última hora. El desplazamiento 0,1 regulariza a resolución del dato | Contiene A30. Ventanas anidadas. Mantenerlo en P2 y P3. P05 M1 frente a B3 ya cuestiona su valor aislado |
| E30, últimos 30 min | `pre30_eficiencia` = abs(x₃₀ − x₀)/Σ abs(rᵢ), cero si el recorrido es nulo | Persistencia relativa del tramo previo medida en cierres | Puede ser alta en un solo salto o una trayectoria pequeña. Covaría con X30. Evaluar conjuntamente en P3 |
| X30, últimos 30 min | abs(2 × `pre30_posicion_cierre` − 1), posición = (x₃₀ − L*)/(H* − L*), 0,5 si plano | Cierre extremo respecto a máximos y mínimos, incluso con recorrido ineficiente | Muy próxima a F06 previa. Evitar duplicación y cortes ajustados. P3 frente a P2 en las mismas fechas |

Si el rango medio de la media hora anterior es A_ant, entonces A60 = (A30 + A_ant)/2. R está acotada superiormente por ln 2. El par (A30,R) permite recuperar A60. Añadir A60 no introduce una nueva medición. La velocidad neta absoluta a horizonte fijo equivale a dividir el desplazamiento por una constante.

## Qué indican las asociaciones internas

Se calcularon 108 correlaciones de Spearman con rangos medios por plaza y año entre entradas, d, u inferior y la nueva etiqueta descriptiva inequívoca. Son asociaciones marginales de los pares de 2018 y 2019. Se muestran mínimos y máximos de seis celdas, sin elegir indicadores por el mejor valor.

| Entrada | Con d | Con u inferior | Con Y_inf |
|---|---:|---:|---:|
| A30 | 0,080 a 0,243 | −0,076 a 0,085 | −0,099 a 0,125 |
| R | −0,056 a 0,183 | −0,066 a 0,173 | −0,088 a 0,084 |
| E30 | −0,091 a 0,103 | −0,079 a 0,140 | −0,010 a 0,109 |
| X30 | −0,027 a 0,062 | −0,017 a 0,058 | −0,030 a 0,133 |

A30 se asoció positivamente con d en las seis celdas. Su asociación con el evento conjunto en Londres pasó de −0,099 a +0,116. E30 y X30 se correlacionaron entre 0,381 y 0,439. A30 y R entre 0,171 y 0,447. Las relaciones observadas no establecen causalidad ni descartan relaciones no lineales. Probar E30 y X30 como bloque limita las oportunidades de escoger el resultado favorable. Ese contraste tampoco permite atribuir un efecto a una de ellas por separado.

**Mecanismo plausible.** Si una trayectoria es el producto de una escala σ positiva y una forma aleatoria independiente, d y m crecen con σ y las dos u se mantienen. El evento d ≥ a, m ≤ b exige simultáneamente σ ≥ a/d₀ y σ ≤ b/m₀ para formas positivas. Aumentar actividad puede primero ayudar y luego perjudicar. La curva de P2 admite esa posibilidad. El modelo de escala ilustra una limitación lógica, sin suponer que el EUR/USD lo siga.

**Conclusión de suficiencia.** El soporte permite evaluar una hipótesis parsimoniosa. La información incremental sobre orden del recorrido aún es incierta. Ningún resultado actual identifica un techo de predictibilidad de todos los métodos posibles con OHLC.

## Una sola ampliación condicional y familias descartadas

**Candidata C1 únicamente en otra versión.** Si una revisión de errores autorizada documenta sensibilidad a saltos frente a actividad difusa, considerar concentración J30 = max(rᵢ²)/Σrᵢ², cero cuando el denominador se anula. Captura cuánto del movimiento cuadrático procede del minuto dominante. Se obtiene de la misma ruta BID M1 previa de 30 minutos al corte C. Requiere reconstrucción autorizada de incrementos individuales, ausentes de la tabla agregada. Su fundamento es la descomposición de variación realizada [6, 38]. Un minuto dominante no demuestra un salto informativo.

Hipótesis incremental de C1 frente a P3 en idénticas fechas y con la misma arquitectura. Riesgo de redundancia con E30, heterogeneidad de cotizaciones y elección oportunista de ventana. Requerir una comparación única preregistrada, con potencia propia, y abandonar si el límite superior simultáneo no alcanza su margen. Sin historia independiente, archivar la idea. No añadirla ahora.

| Familia obtenible de OHLC | Construcción de ejemplo | Decisión |
|---|---|---|
| Variación realizada | RVₕ = Σrᵢ². Con desviación poblacional s de P01, RV = h s² + (Σrᵢ)²/h | Reconstruible. Repite escala y recoge ruido M1. No sumarla automáticamente a A30 [5–7] |
| Asimetría | Σ signo(rᵢ)rᵢ²/RV | Requiere incrementos. El signo puede romper la simetría buscada. El absoluto conserva concentración parcial |
| Reversión y memoria | Correlación de rᵢ con rᵢ₋₁ o frecuencia de cambios de signo no nulos | 29 pares, discreción y rebotes de cotización. Algunos conteos ya existen [8] |
| Complejidad | Entropía de permutaciones, −Σ p log p/log(6), orden 3 | 28 ternas solapadas y empates. Sensible a convención de ceros [11] |
| Multiescala | R y rangos de 30, 60 y 120 minutos sobre M1 | P03 ya ensayó razones relacionadas. Ventanas largas cambian cobertura. Evitar búsqueda de escala [7] |
| Distancias | Distancias normalizadas al máximo y mínimo de 30 minutos | Su mínimo es (1 − X30)/2. Redundancia exacta para rango positivo |

## Qué exigiría otras fuentes o una nueva autorización

| Información | Disponibilidad real y criterio |
|---|---|
| Régimen de actividad | Terciles de A30 con umbrales del ajuste para diagnóstico. Un estado latente requeriría filtrado causal. El suavizado con observaciones posteriores filtra futuro [12] |
| Calendario y horario | Día hábil, apertura, lunes y desfase se derivan de la agenda. Usarlos como estratos. Festivos especiales y eventos económicos requieren fuentes independientes |
| Sesión anterior | De M1 puede extraerse d de la última apertura completamente madura o actividad hasta C, con la plaza y antelación registradas. Sesiones de nueve horas pueden solaparse. Una sesión sin terminar queda excluida |
| Dependencia entre plazas | Mismo instrumento y fechas. Preferir remuestreo conjunto y controles por plaza. Una futura comparación con información previa requiere ventanas causales, purga y control de ausencia estructural [4] |
| Anuncios | La compresión anterior puede tener otras causas. Sólo un calendario histórico disponible en ese instante identificaría anuncios programados. La sorpresa publicada después de C queda prohibida [2–3, 39] |
| Liquidez, diferencial y profundidad | Velas planas y rangos no identifican liquidez. Se requieren ASK sincronizado, cotizaciones contemporáneas y, para profundidad, información de libro. BID solo no recupera esos campos |
| Ticks y frecuencia | Dos secuencias pueden tener idéntico OHLC con distinto orden, frecuencia y duración. Requerir mensajes con secuencia y recepción. La cuenta de velas presentes no cuenta actualizaciones |
| Otros mercados | Cruces de divisas, tipos y futuros requerirían derechos de uso, relojes sincronizados, datos históricos de publicación y una pregunta multifuente distinta |

**Decisión D.** Ninguna fuente de mercado adicional es necesaria para decidir si merece la pena P06 interno. La documentación del proveedor y los sellos de recepción son indispensables para acreditar disponibilidad real. Resolverlos en paralelo antes de cualquier pretensión operativa. No se consultaron fuentes de mercado nuevas. La bibliografía informa mecanismos y riesgos, sin añadir variables a las tablas.

## Comparación de modelos y control de complejidad

| Método | Utilidad posible | Dictamen |
|---|---|---|
| Mediana y regresión cuantílica | Punto central o cola de d con pérdida coherente [13, 21] | Retener P05 y sólo considerar τ = 0,90 como pregunta secundaria posterior |
| Logística ridge | Probabilidades directamente vinculadas a las dos etiquetas, regularización explícita [40] | Prioridad. Verificar calibración y separación. Conservar frecuencias simples |
| Aditivo generalizado | Representar curvatura suave de actividad y geometría [41] | P2 ya tiene dos bisagras. Ampliar sólo con evidencia de falta de ajuste recurrente |
| Árbol simple | Umbrales e interacción legibles | Pocos positivos por hoja y cortes inestables entre años. Aplazar |
| Random Forest | Promedio de particiones e interacciones [42] | Puede fragmentar combinaciones raras. Exigir calibración cronológica y comparación incremental posterior |
| Gradient Boosting | No linealidad adaptativa [43] | Profundidad, tasa e iteraciones crean muchas decisiones. Sin justificación para una búsqueda actual |
| SVM | Separación por margen y núcleos [44] | La distancia al margen requiere calibración fuera de ajuste. No gana prioridad por el nombre del repositorio |
| Probabilístico conjunto | Modelo multinomial de tres estados o ley completa de (d,m) | Dos binarias anidadas requieren menos estructura. Sólo 21 ambiguas internas, con escaso soporte de una tercera clase |
| Jerárquico | Compartir regularización y pendientes entre plazas | Posible reducción de varianza con diferencias estructurales. Tres grupos estiman mal la heterogeneidad. Aplazar |
| Cambio de régimen | Estado persistente no observable [12] | Riesgo de identificar un año como régimen. Exigir filtrado, transiciones suficientes y estabilidad |
| Supervivencia | Tiempo a primera llegada, censura e intervalos | Responde a otra pregunta. El orden intraminuto es desconocido |
| Selectivo y ranking | Ajustar prioridad a cobertura [17–18] | Ordenar por p_inf y abstenerse. Evitar optimizar pares como si generaran miles de casos independientes |

El primer ajuste por plaza tendría unas 519 o 520 etiquetas totales. Comparar muchos algoritmos consumiría la escasa información temporal en selección. Ninguna obra citada establece que un algoritmo sea superior para este evento concreto.
