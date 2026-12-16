# C02-R — Auditoría independiente previa a C03 (encargo para Astra)

## 1. Rol y propósito

Actúa como investigador científico senior y auditor independiente de software cuantitativo, microestructura, estadística, ingeniería de datos y reproducibilidad. Usa el máximo esfuerzo de razonamiento disponible. Evalúa críticamente el sistema C02 de caracterización integral y neutral de sesiones EUR/USD BID OHLC M1. No presupongas que el diseño C01 ni la implementación C02 son correctos. No repitas una investigación general sobre Forex: contrasta contrato, código, pruebas y evidencia, busca contraejemplos y emite un dictamen de aptitud para un piloto descriptivo real, condicionado a sus permisos.

Repositorio privado: https://github.com/manuelrinconm/svm-forex-aperturas
Rama de publicación: research/caracterizacion-sesiones
Revisión congelada que debes auditar: [01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba](https://github.com/manuelrinconm/svm-forex-aperturas/commit/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba).
Fecha del encargo: 15 diciembre 2026. Comprueba que la rama actual desciende de la revisión congelada y registra toda divergencia. No mezcles revisiones ni atribuyas pruebas de una revisión a otra.

## 2. Lectura obligatoria

### Contrato científico y antecedentes
- [Índice C01](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/README.md), [calendario](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/CALENDARIO_Y_HORIZONTES.md), [diccionario](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/DICCIONARIO_METRICAS.md), [esquema](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/ESQUEMA_DATOS.md), [protocolo](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/PROTOCOLO_DESCRIPTIVO.md), [plan T01–T15](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/PLAN_PRUEBAS.md), [hoja de ruta](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/HOJA_DE_RUTA.md), [control](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/ANEXOS/control.json), [calendario de referencia](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/ANEXOS/calendario_2016_2019.csv).
- [Informe C02.1–C02.2](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/C02_1_2_RESULTADO_SINTETICO.md) y [C02.3](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/C02_3_RESULTADO_SINTETICO.md), incluidos límites reconocidos.
- Para paridad contractual de 30 y 540 minutos, consultar código heredado [perfiles_sesion.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/perfiles_sesion.py), [preparar_aperturas.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/preparar_aperturas.py), [caracterizar_sesiones.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/caracterizar_sesiones.py) y [analizar_multianual.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/analizar_multianual.py). No consultar sus archivos de mercado ni reejecutar histórico.

### Implementación y pruebas que auditar
- [caracterizacion/calendario_c02.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/calendario_c02.py)
- [caracterizacion/medicion_c02.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/medicion_c02.py)
- [caracterizacion/lector_c023.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/lector_c023.py)
- [caracterizacion/integracion_c023.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/integracion_c023.py)
- [caracterizacion/publicacion_c023.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/publicacion_c023.py)
- [caracterizacion/estadistica_c023.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/estadistica_c023.py)
- [tests/test_calendario_c02.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/tests/test_calendario_c02.py)
- [tests/test_medicion_c02.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/tests/test_medicion_c02.py)
- [tests/test_integracion_c023.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/tests/test_integracion_c023.py)
- [.github/workflows/c021-calendario.yml](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/.github/workflows/c021-calendario.yml)
- [.github/workflows/c022-medicion.yml](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/.github/workflows/c022-medicion.yml)
- [.github/workflows/c023-integracion.yml](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/.github/workflows/c023-integracion.yml)
- [.github/workflows/test.yml](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/.github/workflows/test.yml)

Evidencia declarada, que debes verificar y no asumir como propia:
- [C02.1: 4/4](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49689390764), job 153058903020; 1.043 fechas, 3.129 anclas y contraste completo BASE/LD16.
- [C02.2: 6/6](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49689549770), job 153059426333; 8.420 secuencias artificiales, 156 cotejos heredados.
- [C02.3: 6/6](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49690392598), job 153062316115.
- [Suite general: 160/160](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49690397790), job 153062334102, commit 67dcd2df3bdbad26c046ed9394ab9efdae0b450e. Diferenciar esta ejecución de cualquier prueba adicional propia.
- Entorno declarado Python 3.12.16, tzdata 2026.6/IANA 2026f, NumPy 2.3.5, PyArrow 22.0.0. Verificar bytes y versiones reales.

## 3. Alcance obligatorio y restricciones

Usa exclusivamente calendario, código, documentación y datos artificiales generados para esta auditoría. Haz checkout disperso de los archivos necesarios; no descargues ni leas cotizaciones reales, derivados individuales de mercado ni reserva 2025–2026. Los cinco derivados de 6.998 jornadas 2016–2024 ya publicados se conservan intactos: no necesitas sus filas. No uses el prefijo histórico de 198.495.104 bytes para C03. No determines el corte del piloto leyendo el CSV mixto. No solicites ni concedas autorizaciones en nombre del propietario. No habilites CLI histórica, no entrenes modelos, no califiques jornadas, no predigas, no hagas backtesting ni operaciones. No cambies código de producción, parámetros científicos, flujos CI preexistentes ni datos. Puedes escribir verificadores y pruebas nuevas aislados dentro de la carpeta de auditoría; las correcciones de producción se realizarán después de revisar el dictamen. No hagas merge, force-push ni alteres historia.

## 4. Auditoría exigida

A. Calendario: reconstruye independientemente la agenda 2016–2019 y verifica fechas, UTC, TZif, límites semiabiertos, días festivos desconocidos, semanas, cambio de hora, 65 fechas de desalineación, BASE/LD16, duraciones, fases, 2.086 intersecciones positivas y 1.043 vacías, 1.335.960 minutos únicos y 353.700 compartidos BASE. Prueba alias P100 y coincidencias NY parcial/traslape/fase; evita contabilizar dos veces un intervalo físico incluso entre escenarios. Comprueba que se rechaza el dominio no autorizado.

B. Matemática: revisa cada definición del diccionario C01 y compara con una referencia escalar independiente, no con la misma implementación. Examina ticks exactos, ambas direcciones, cotas D/U ajustadas bajo orden intravela desconocido, recorrido mínimo OHLC, saltos entre barras, nulos, cero, reflexión, traslación, empates, episodios y censura, Q y RV_log, conservación y devolución. Verifica que cada prefijo se oriente exclusivamente por su propio cierre. Incluye pruebas generativas reproducibles, enumeración de caminos intravela y contraejemplos mínimos; comprueba desbordamientos y paridad sintética C30/540. No confundas cotas de identificación con incertidumbre estadística. Identifica requisitos incompletos, incluida medición del cambio de precio en límites de fases si falta.

C. Custodia/lector (prioridad alta): examina autorización antes de abrir cualquier origen, integridad del manifiesto, identidad y revisión, alcance temporal, lectura física sin exceder B (incluye archivos artificiales de varios bloques y centinelas), truncamiento, hash, final de registro, archivos temporales, interrupciones, cabecera, formatos CSV/decimal con y sin comillas, precisión, ambigüedad, volumen no utilizado, consolidación independiente del orden, sellos Helsinki inexistentes/ambiguos, límite UTC 2020 y datos fuera de secuencia. Verifica que el reloj no sea sustituido sin identificación. Distingue condición lógica de autorización de una barrera de seguridad real; no pruebes eludir controles con cotizaciones reales. Revisa cómo certificar el corte del piloto a partir de una fuente ya segregada, sin acceder a la reserva; no inventes bytes ni hashes.

D. Integración y almacenamiento: casos sintéticos con varias fechas y años, huecos al inicio/fin y en traslapes, duplicados, inválidos, ausencia total, cobertura independiente de cada horizonte, filas de agenda, claves y relaciones, máscaras, motivos de nulidad y tipos Arrow. Comprueba orden global, integridad de cobertura y claves, unicidad entre escenarios, partición y manifiesto, identidad reproducible del run, consistencia entre inventario y filas realmente escritas, esquemas aun en tablas vacías. Prueba interrupciones, archivos corruptos, destino preexistente y concurrencia cooperante; declara límites de atomicidad. Examina memoria y escalabilidad por fecha; si es viable, mide tiempo/RAM con un conjunto artificial grande, identifica plataforma y dimensiones, no extrapoles como rendimiento comprobado de mercado. Revisa qué campos de trazabilidad y vistas faltan para cumplir C01.

E. Estadística: cuantiles tipo 7, n=0/1/2/empates, rechazo de NaN/inf, denominadores, vistas emparejadas vs disponibles, claves de fecha, alias, remuestreo de agenda completa dentro de cada año sin envolver, índices compartidos y semilla/huella reproducible; comprueba que se preservan máscaras y dependencia. Distingue primitivas implementadas de productos C04 aún pendientes (tablas completas, perfiles, correlaciones, 6.000 réplicas y resúmenes). No inventes resultados de mercado.

F. Pruebas y reproducibilidad: contrasta cada requisito T01–T15 con código, prueba existente, prueba nueva, resultado y riesgo residual. Reproduce las pruebas específicas usando únicamente archivos sintéticos, no el histórico. Si ejecutas la suite general, inspecciona primero que no acceda a datos no autorizados; de lo contrario limita la ejecución y explica por qué. Registra comandos, versiones, commit, semillas, hashes, resultados positivos y negativos, fallos y tiempo. Si una prueba no se puede ejecutar, márcala no ejecutada, nunca aprobada. Los logs ajenos son evidencia reportada, no reproducción independiente.

## 5. Dictamen y criterio de parada

Emite uno de estos estados para C02: APTO TÉCNICAMENTE CON CONDICIONES, REQUIERE CORRECCIONES ANTES DE C03, o NO APTO. La primera opción no autoriza datos reales. Clasifica hallazgos CRÍTICO/ALTO/MEDIO/BAJO con identificador, archivo y línea, requisito, evidencia reproducible, impacto, corrección recomendada y criterio de aceptación. Un defecto de alcance, pérdida de agenda, error matemático, duplicación física, corrupción o fuga de datos que comprometa resultados bloquea C03. No conviertas 160/160 en prueba de ausencia de defectos.

Distingue pendientes de C02 (corregir antes del piloto), requisitos de custodia C03 (autorización del propietario, ratificación provisional Europe/Helsinki y sello inicio, manifiesto certificado 2016–2019 con fin exclusivo 2020-01-01T00:00Z, CLI autorizada, paridad histórica C30/540 y controles de cobertura) y trabajo propio de C04. No exijas el procesamiento 2020–2024 hasta autorización nueva. Entrega un orden concreto de correcciones y pruebas; si no hay hallazgos bloqueantes, describe el procedimiento mínimo de preparación C03 y los límites restantes.

## 6. Publicación obligatoria de la auditoría

Publica directamente en el repositorio privado, rama research/caracterizacion-sesiones, bajo `docs/revision_tecnica_c02/` (carpeta nueva; si ya existe, conservar evidencia y crear versión sin sobrescribir). No basta con entregarme un PDF en el chat.

Entregables:
- `README.md`: índice, revisión auditada, dictamen, resumen, enlaces, estado de reproducción y limitaciones.
- `DICTAMEN_TECNICO_CIENTIFICO.pdf`: informe formal legible con evidencia, análisis, resultados, decisiones y alcance.
- `HALLAZGOS.md`: registro priorizado con contraejemplos y criterios de corrección.
- `MATRIZ_TRAZABILIDAD.md`: C01 frente a C02 y T01–T15, cubierto/parcial/no cubierto/no ejecutado.
- `PLAN_CORRECCIONES.md`: tareas exactas para el desarrollador, dependencias y pruebas de aceptación.
- `CONTINUIDAD_C03.md`: condiciones de entrada y punto de parada; sin autorización implícita.
- `EVIDENCIAS/`: scripts de prueba independientes, fixtures exclusivamente artificiales, logs, comandos, versiones, resultados JSON/CSV y semillas cuando proceda. Excluir credenciales, rutas privadas y precios reales.
- `SHA256SUMS`: hash SHA-256 de cada archivo publicado excepto el manifiesto mismo; verificación tras publicación.

Verifica remota y explícitamente cada archivo, tamaño, hashes y commits; no afirmes haber publicado lo que no pudiste verificar. Si el PDF no puede subirse por las herramientas disponibles, conserva informe Markdown íntegro en la misma carpeta y explica el bloqueo; no simules un PDF. Añade a README la primera tarea exacta siguiente, sin alterar los documentos de referencia ni el código existente. Responde al propietario con el dictamen, hallazgos por severidad, recuento de pruebas realmente reproducidas, enlace a la carpeta, commit(s), limitaciones y siguiente paso. Mantén C03 bloqueada hasta revisión y autorización explícita del propietario.
