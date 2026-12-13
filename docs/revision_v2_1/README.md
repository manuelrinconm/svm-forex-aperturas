# Revisión científica final de V2 / V2.1 — 13 diciembre 2026

**Revisión concluida.** [Consultar las conclusiones y los próximos pasos](CONCLUSIONES.md) · [Abrir el dictamen científico completo en PDF](Dictamen_final_EURUSD_V2_1.pdf)

## Material de revisión
Esta carpeta reúne evidencia estadística de las ejecuciones retrospectivas 2016–2024. No se modificaron los algoritmos al preparar el material.

| Archivo | Filas de datos | Procedencia |
|---|---:|---|
| frecuencias_anuales.csv | 324 | Original verificado byte a byte |
| sensibilidad.csv | 252 | Original verificado byte a byte |
| apertura_vs_sesion.csv | 18 | Exportación tabular; posibles diferencias de redondeo de coma flotante |
| estabilidad_anual.csv | 90 | Exportación tabular; posibles diferencias de redondeo |
| sensibilidad_fases.csv | 720 | Exportación tabular; posibles diferencias de redondeo |
| referencias_cronologicas.csv | 540 | Exportación tabular; posibles diferencias de redondeo |
| manifiesto_v2.json | — | Original verificado byte a byte |
| manifiesto_clasificacion.json | — | Original verificado byte a byte |

Las cuatro exportaciones de validación no deben usarse para comprobaciones de hash de los CSV originales. El paquete **Revision_Astra_V2_1_EURUSD.zip** se entrega como adjunto de chat, no está en GitHub. Contiene los originales de las ocho tablas/manifiestos anteriores, el perfil V2 de 48.986 registros, las categorías V2.1 de 83.976 registros, el informe PDF independiente anterior y SHA256_archivos.json. SHA-256 del ZIP: 160adfaf2112125952df3e943864829e587b59852d71c9eec3d878ccf5a21010. Se verificó el ZIP, el hash del perfil y los tres CSV de clasificación contra sus manifiestos. No incluye precios originales, NPZ de ventanas ni datos de reserva.

## Prompt de revisión independiente

Actúa como investigador científico senior de estadística, series temporales, microestructura FX y metodología cuantitativa. Audita la definición de calidad observable de las sesiones EUR/USD y sus aperturas. No presupongas que los terciles son válidos ni que debe existir una nota única. Usa el máximo esfuerzo de razonamiento y cálculos reproducibles.

Repositorio privado: manuelrinconm/svm-forex-aperturas. Rama research/caracterizacion-sesiones. Lee esta carpeta completa y fija el commit revisado. Lee docs/INFORME_MAESTRO_CARACTERIZACION_SESIONES.md, docs/PROTOCOLO_PERFILES_POTENCIAL_V1.md, docs/PROTOCOLO_CONTROL_N1_PILOTO.md, docs/CALIFICACION_EXPERIMENTAL_V1.md, docs/CALIFICACION_DESCRIPTIVA_V2.md, docs/VALIDACION_V2_Y_OBJETIVO_CANDIDATO.md y docs/CLASIFICACION_ORDINAL_V2_1.md. Revisa especialmente caracterizacion/calificar_sesiones_v2.py, caracterizacion/clasificar_calidad_v2.py y sus pruebas. Lee el PDF del ZIP adjunto y verifica sus hashes. Si faltan datos o no puedes ejecutar código, delimita qué se verificó y qué no.

### Preguntas obligatorias
1. Reproduce las 83.976 clasificaciones desde perfil_v2.csv, usando código del repositorio y una comprobación independiente. Comprueba claves, cohortes, percentiles cruzados, empates, ceros, exactitud racional, integridad y casos de frontera. Audita posibles fugas temporales y distingue referencia fija de 2016–2019 y móvil anterior a cada año. Identifica fallas de código o documentación y propone pruebas.
2. Evalúa científicamente la V2 (magnitud, intervalo de forma relativa y retroceso absoluto) y la V2.1 (alta, media, baja, mixta, indeterminada). ¿Los terciles son únicamente una convención? ¿Es útil esa consulta ordinal o distorsiona el objetivo? ¿Hay casos de magnitud alta pero adversidad absoluta excesiva, y casos de baja magnitud con forma elevada? No fuerces una clasificación universal ni una ponderación sin utilidad explícita.
3. Analiza diferencias por plaza, horizonte, año, régimen observable y sensibilidad a cortes, referencias, incertidumbre intravela y ventanas disjuntas. Cuantifica prevalencia, cambios de categoría, retención y abstención, no solo porcentajes de altas. Distingue estabilidad descriptiva de predictibilidad. Usa fechas UTC agrupadas y bloques si haces inferencia; no trates inicios solapados como independientes. No selecciones la mejor especificación retrospectivamente.
4. Contrasta apertura desde minuto cero con sesión completa (medianas de todos los inicios). El proyecto quiere anticipar oportunidades alrededor de aperturas, pero todavía no se ha ratificado una única variable objetivo. Evalúa la propuesta de vector de apertura (d0, u0_inf, u0_sup) a 30 minutos y sus limitaciones, comparándola con objetivos de sesión completa, colas e impulsos. El horizonte de 30 minutos es candidato por el planteamiento original, no un óptimo demostrado. Mantén retroceso absoluto visible; distingue calidad típica de presencia de episodios excepcionales. No confundas calidad observable con seguridad, rentabilidad o probabilidad de éxito.
5. Emite un dictamen explícito: aprobar V2 como medición descriptiva; aprobar, modificar o descartar V2.1 como interfaz ordinal; recomendar qué objetivo continuo u ordinal congelar para la fase predictiva, y qué incertidumbres impiden hacerlo. Si faltan experimentos imprescindibles, especifica el mínimo, criterio de aceptación y efecto sobre la decisión. No prolongues investigación sin una pregunta concreta.
6. Diseña, sin entrenar, el protocolo siguiente: instante exacto de predicción, ventanas previas de al menos 30 minutos con velas cerradas, eventual actualización durante la apertura como tarea distinta, variables permitidas, separación cronológica, purga de intervalos solapados, referencias simples, pérdidas por componente, pruebas de fuga y criterios de aprobación. No uses información futura ni datos posteriores como predictores. La convención Europe/Helsinki y sello inicial sigue pendiente de confirmación documental.

### Restricciones
EUR/USD, OHLC M1 BID, únicamente derivados 2016–2024 autorizados; 2020–2024 ya explorado y no es prueba ciega. Reserva 2025–2026 cerrada. No backtesting de órdenes, entrenamiento ML, entradas/salidas, stop loss, take profit, variables externas ni cambios en GitHub. No inventes resultados ni referencias. Si requieres NPZ originales para alguna comprobación, indícalo sin inventar acceso. N1 de 39 réplicas es exploratorio y no valida predicción. No atribuyas rentabilidad al indicador.

### Entregable
Informe con evidencia numérica reproducible, código de auditoría o pseudocódigo, hallazgos críticos con severidad, tablas por objeto/plaza/horizonte, decisión justificada, especificación congelable de la medición y del objetivo candidato, y protocolo predictivo listo para implementación posterior. Distingue bloqueos de medición, de etiquetado y de predicción. Incluye fuentes científicas verificables si aportan a la decisión y no repitas toda la investigación anterior. Termina con una decisión de avanzar o no avanzar hacia diseño predictivo y las condiciones exactas para hacerlo.