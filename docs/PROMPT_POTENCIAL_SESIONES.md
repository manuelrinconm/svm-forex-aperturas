# Encargo de revisión científica independiente: potencial de sesiones EUR/USD

Actúa como investigador cuantitativo independiente especializado en microestructura, series temporales, estadística y aprendizaje automático financiero. Revisa la caracterización realizada en el repositorio privado manuelrinconm/svm-forex-aperturas, rama research/caracterizacion-sesiones. Lee primero docs/INFORME_MAESTRO_CARACTERIZACION_SESIONES.md, docs/CARACTERIZACION_SESIONES_EURUSD.md y el código de caracterización. Si no tienes acceso a GitHub, solicita esos documentos; no inventes resultados. Distingue resultados observados, hipótesis y propuestas.

## Pregunta central
¿Qué características objetivas distinguen las sesiones completas del EUR/USD con mayor potencial observable de trading, independientemente de la dirección, sin presuponer una estrategia de entrada o salida?

## Contexto y restricciones
- 6.998 sesiones completas, BID OHLC M1, 2016–2024, ventanas convencionales de nueve horas: Tokio 09–18, Londres y Nueva York 08–17 locales. 2025–2026 quedan reservados y no se deben consultar.
- Diez dimensiones ya medidas: magnitud, dirección, velocidad, duración, excursión contraria desde apertura, retrocesos internos, eficiencia, permanencia, estructura y distribución temporal.
- Hipótesis a cuestionar: movimientos amplios y rápidos con pocos retrocesos relativos y absolutos podrían ser más interesantes. Mayor excursión no equivale a tendencia sostenida.
- No uses volumen, ASK ni variables externas como predictores. No definas aún reglas de entrada, salida, SL, TP, ni ejecutes backtesting, entrenamiento o modificaciones del repositorio. Se permite investigación bibliográfica y diseño metodológico; no abrir la reserva.
- 2016–2019 y 2020–2024 ya se han examinado; no los presentes como una prueba ciega. No fijes pesos, umbrales o una clase positiva sin justificación. Es admisible concluir que no existen clases naturales.

## Encargo
1. Audita las definiciones actuales: excursión dominante/contraria, velocidad, retrocesos, eficiencia y concordancia. Señala dependencia algebraica (D/t frente a A/D), selección retrospectiva, censura, extremos intraminuto, solapamiento y volatilidad intradía. Considera que el extremo menor precede al mayor en 80,90% de sesiones y en 80,93% de un control gaussiano simple reproducido; no lo interpretes como señal.
2. Distingue potencial de toda la sesión, potencial desde apertura y potencial de impulsos en cualquier momento. Propón una definición primaria adecuada y explica qué información se pierde con cada elección. No confundas potencial geométrico retrospectivo con oportunidad ejecutable.
3. Investiga alternativas reproducibles para caracterizar alto potencial: dominancia de Pareto y robustez frente a escala, cuantiles multivariantes, agrupamientos y estabilidad, medidas de desplazamiento/tiempo/retroceso, primeras llegadas, cambio direccional y recorridos ordenados. Compara ventajas, desventajas y si realmente requieren pesos o cortes. Evita premiar dos veces la misma propiedad. No asumas que un método complejo supera uno simple.
4. Diseña referencias nulas que preserven en grados distintos la volatilidad intradía, autocorrelación y dependencia temporal. Diseña evaluación cronológica, bloques por fecha/semana y sensibilidad por plaza, año, régimen, horarios, escala, extremos y censura. Evita fuga temporal y selección múltiple no controlada. Explica cómo detectar patrones espurios y cuándo rechazar la hipótesis.
5. Propón un procedimiento concreto para decidir, a partir de los datos, si conviene una etiqueta binaria, ordinal, objetivo continuo o vector multiobjetivo. Separa la futura capacidad predictiva antes de apertura y durante sesión de la rentabilidad neta, que necesitará supuestos de ejecución y costes no disponibles en BID OHLC.
6. Prioriza bibliografía académica verificable; incluye autores, año, título, DOI o URL comprobados y limita las afirmaciones al respaldo real de cada fuente. Si no puedes verificar una cita, indícalo.

## Entregable esperado
- Dictamen crítico de la caracterización y pregunta de investigación refinada.
- Comparación de métodos candidatos y recomendación principal con justificación y alternativa simple.
- Definiciones matemáticas, unidades, casos límite y pseudocódigo reproducible (no ejecutar ni cambiar GitHub).
- Protocolo de experimentos, controles nulos, criterios de descarte y evaluación de estabilidad.
- Especificación de insumos y salidas que luego implementará el equipo en la rama de investigación.
- Incertidumbres, decisiones pendientes y bibliografía verificada.

El objetivo no es encontrar una estrategia rentable ni confirmar nuestras intuiciones, sino definir rigurosamente qué se entenderá por mayor potencial observable antes de construir cualquier modelo predictivo. No apruebes una definición solo por ajustarse bien al histórico.
