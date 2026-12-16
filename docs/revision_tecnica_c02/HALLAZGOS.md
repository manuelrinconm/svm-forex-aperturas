# Registro de hallazgos · C02-R

**Corte [01d735c](https://github.com/manuelrinconm/svm-forex-aperturas/commit/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba).** Las líneas corresponden a esa revisión. La evidencia de cada control está en [resultados.json](EVIDENCIAS/resultados.json) y su reproducción en [auditar.py](EVIDENCIAS/auditar.py). Los identificadores C01–C14 de este registro designan ensayos del lector.

## R01 · CRÍTICO · El cierre se confunde con el volumen

**T11, T12.** [lector_c023.py, líneas 56–89 y 116–119](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/lector_c023.py#L56-L89). También aparece en [analizar_multianual.py, 51–78](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/analizar_multianual.py#L51-L78). La segmentación sin comillas admite enteros y fracciones en OHLC y reserva uno o dos fragmentos finales al volumen. Filtra los candidatos por coherencia económica antes de decidir qué campos había en la fila.

**Prueba C09.** El generador escribe cuatro precios de coma decimal y un volumen entero en este orden. El ejemplo omite el sello para mostrar únicamente el contenido numérico.

    1,10000,1,20000,0,90000,1,123456,0

La intención declarada es abrir en 1,10000, máximo 1,20000, mínimo 0,90000 y cierre 1,123456. El último precio excede cinco decimales. El lector acepta el cierre entero 1 y asigna los dos fragmentos finales al volumen. Con un cierre 1,30000 superior al máximo sucede lo mismo. Una fila sin volumen puede sufrir una reinterpretación parecida. Ambos lectores coinciden en el error bajo este formato de prueba. La paridad heredada sola no basta.

**Efecto C11.** Después de 29 barras artificiales con apertura y cierre 1,10, la fila anterior deja un C30 `COMPLETA` con 10.000 ticks de desplazamiento artificial. La magnitud correcta está indeterminada. Corresponde invalidar ese minuto. No se ha demostrado la presencia de este formato o defecto en el histórico.

**Corrección y aceptación.** Fijar el dialecto y la frontera del volumen por fuente antes de validar precios. Separar la gramática de la coherencia OHLC. Si el custodio no acredita una interpretación única, aislar la fila o detener la fuente. Con el formato declarado por el generador, los tres ejemplos C09 deben ser inválidos y C11 debe producir 29 válidos, un inválido y ninguna métrica. Mantener C08, C10 y C12. Nunca inferir un precio por su aparente plausibilidad.

## R02 · ALTO · La agenda puede perder fechas

**T12, T13.** [integracion_c023.py, 53–87](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/integracion_c023.py#L53-L87) y [publicacion_c023.py, 84–100](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/publicacion_c023.py#L84-L100). El generador normal recorre todos los días. El publicador confía en que cada lote llega una sola vez, completo y en orden. `validar_tablas` verifica claves dentro de un lote, sin contrastar la agenda que debería existir.

**Prueba P04.** Se sustituyó únicamente el iterador de pruebas sobre tres fechas laborales, dos escenarios y tres plazas. El manifiesto de entrada y la revisión permanecieron constantes. Cada variante pasó la función pública de verificación.

| Entrada del publicador | Filas de jornada | Resultado |
|---|---|---|
| Referencia íntegra | 18 | 12 archivos en dos años |
| Repetir el primer día | 24 | Se acepta una clave global repetida |
| Omitir el último día | 12 | Se pierde población |
| Invertir días del segundo año | 18 | Se pierde el orden global |
| Añadir un día fuera del intervalo | 24 | Se excede el alcance declarado |
| Iterador vacío | 0 | Se acepta incluso sin archivos |

En los cinco casos se conserva el mismo `run_id`. La inyección demuestra una carencia del control final. No implica que el iterador predeterminado haya perdido jornadas en los ensayos nominales.

**Prueba D05.** Se aceptaron siete daños locales, incluidos retirar todas las jornadas, eliminar P100, declarar válidos negativos, desligar un extremo de su clave, borrar episodios, atribuir un motivo de nulidad inexistente o cambiar la fecha de una plaza.

**Corrección y aceptación.** Construir una expectativa independiente de fechas y funciones, comprobar el orden al consumir lotes y conciliar todas las claves, extremos, episodios y estados. El cierre debe rechazar las cinco variantes globales y las siete locales antes de publicar. Conservar los días sin filas y el fin de semana sin jornadas. Verificar las seis tablas al releer.

## R03 · ALTO · El inventario no prueba los recuentos

**T13.** [publicacion_c023.py, 51–58 y 90–104](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/publicacion_c023.py#L51-L58). El contador suma filas entregadas a cada escritor. La huella se obtiene del archivo que terminó en disco. La función de verificación comprueba nombres y hashes contra el propio JSON. Una escritura parcial previa al cálculo de la huella queda fuera de esa comparación.

**Prueba P06.** Se usó un escritor de prueba que descartó sólo el lote de métricas sin emitir una excepción. El Parquet cerrado era válido, con el esquema previsto. El publicador lo renombró al destino final.

| Comprobación | Declarado | Relectura independiente |
|---|---|---|
| Filas de métricas | 1 | 0 |
| Integridad binaria contra el manifiesto | Aceptada | Coincide con el archivo vacío |
| Correspondencia con intervalos completos | Implícita | Falta la medición |

No se observó que PyArrow perdiera lotes por sí solo. El defecto consiste en certificar un conjunto que carece de una fila exigida. En P02, una corrupción de bytes posterior a calcular las huellas sí se detectó.

**Prueba P05.** Se alteraron por separado el conteo de métricas a 999, la revisión, el identificador, la entrada y las huellas de zonas. Las cinco variantes del manifiesto pasaron. El verificador no reconstruye la identidad ni exige una declaración externa de lo esperado.

**Corrección y aceptación.** Cerrar y reabrir cada Parquet antes de publicar. Comparar esquemas, particiones, grupos, filas efectivas y conjuntos de claves con el plan y con los valores esperados. Calcular una huella canónica de filas antes y después de escribir para detectar cambios que conservan el conteo. Recalcular la identidad, conservar un digest del manifiesto fuera del directorio y rechazar P05/P06. No tratar un hash autocontenido como prueba de procedencia.

## R04 y R05 · ALTO · Custodia y procedencia

**R04 · T09.** [lector_c023.py, 33–44 y 121–126](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/lector_c023.py#L33-L44). El SHA-256 se calcula sobre los bytes recibidos de la fuente. Del temporal sólo se comprueba el tamaño. La función de análisis abre después el archivo por su nombre. En C13 se inyectó un cambio accidental de igual longitud entre copia y análisis. El lector devolvió 100.000 ticks en lugar de 110.000 con la misma declaración de entrada.

El ensayo usa una sustitución deliberada en un directorio efímero artificial. La copia normal llegó íntegra. Para aceptar la corrección, verificar el flujo realmente consumido desde la copia privada, conservar la identidad del descriptor y abortar sin publicar si la huella difiere. Comprobar escritura completa y estabilidad del archivo. Una segunda lectura debe limitarse a la copia segregada, nunca al archivo mixto. Conservar el centinela de C02.

**R05 · T09, T10, T13.** [lector_c023.py, 17–31, 100–126](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/lector_c023.py#L17-L31), [integracion_c023.py, 76–80](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/integracion_c023.py#L76-L80) y [publicacion_c023.py, 65–79, 97–101](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/publicacion_c023.py#L65-L101). El flujo normal carga las cuatro zonas verificadas. El lector aislado, en cambio, acepta una zona proporcionada por el llamador. C07 transformó el mismo sello local en 00:00 o en 02:00 UTC manteniendo la declaración Helsinki. C14 aceptó ceros numéricos como booleanos. P10 aceptó cuarenta ceros como revisión. P07 copió una marca artificial de metadatos no previstos.

La condición sintética es una validación de aplicación. No certifica origen, autorización o código ejecutado. No se detectó una filtración real. Exigir un manifiesto tipado con lista cerrada de campos exportables, revisión comprobada por el ejecutor y zona vinculada a TZif. Incluir claves, política de lectura, versiones, identidad del conjunto y huella de resultados diferenciada del identificador de configuración. Aceptar cuando se rechacen las sustituciones, no se exporte la marca y el reloj declarado coincida en toda la ruta.

## R06 y R07 · MEDIO · Recuperación y tramos

**R06 · T09, T13.** [lector_c023.py, 33–44 y 121–126](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/lector_c023.py#L33-L44) y [publicacion_c023.py, 76–83, 102–109](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/publicacion_c023.py#L76-L109). En C04, llamar directamente al auxiliar de copia con SHA incorrecto dejó el destino fallido. El contenedor temporal del lector sí lo limpia en uso normal, confirmado por C03. P08 provocó un error persistente en el cierre de un escritor. Al repetirse el fallo en el bloque de limpieza, quedaron el directorio de preparación y el bloqueo. No apareció un destino definitivo.

**Impacto y aceptación.** Los restos pueden impedir el siguiente intento o conservar archivos parciales. Encadenar limpiezas independientes, preservar la primera excepción y asegurar que sólo se retiran archivos de la propia ejecución. Probar fallos simultáneos de varios escritores y una nueva ejecución exitosa. Documentar recuperación controlada de bloqueos huérfanos. P03 demostró exclusión entre dos escritores cooperantes. La prueba no acredita resistencia a corte de energía, terminación forzosa ni escritores externos.

**R07 · T08 y protocolo por fases.** [medicion_c02.py, 52–55 y 64–82](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/medicion_c02.py#L52-L82), [integracion_c023.py, 28–51](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/integracion_c023.py#L28-L51) y [esquema de salida](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/publicacion_c023.py#L13-L25). D04 une dos cuerpos de 100 a 110 y de 120 a 122. El salto es 10 ticks. Sumar las fases arroja V=12 y Q=104. La trayectoria conjunta tiene V=22 y Q=244. La medición directa es correcta.

O y Z permiten reconstruir el salto si ambas fases son completas. Falta su vista explícita y el primer cuerpo de la fase siguiente para reconciliar V y Q en general. Guardar ese cuerpo o el primer cierre, las claves adyacentes y el motivo si falta un extremo. Para g igual al salto y b al primer cuerpo, añadir `abs(g+b)−abs(b)` a V y `(g+b)²−b²` a Q. Verificar con ambos signos, g=0 y fase incompleta. No derivar R ni retrocesos sumando fases.

## R08 y R09 · MEDIO · Poblaciones estadísticas

**R08 · T14.** [estadistica_c023.py, 14–45](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/estadistica_c023.py#L14-L45). E04 admite el texto `incorrecta` como clave de fecha. E08 quita el primer día del calendario y la función acepta 1.042 fechas. La comprobación interna genera la secuencia entre el primer y el último elemento recibido. No conoce los extremos que se pretendía cubrir.

Si el periodo se acortó por error, las réplicas conservan esa pérdida. Una submuestra deliberada puede ser válida bajo otro contrato. Exigir fecha civil estricta y contrastar el conjunto exacto con el calendario del periodo declarado antes de construir la vista y antes de generar índices. Debe fallar al faltar el primero, último o un día interior. Con una agenda completa, conservar las tres huellas de E06. Si cambia la configuración, documentar el motivo.

**R09 · T14 y denominadores de C04.** [estadistica_c023.py, 14–27](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/estadistica_c023.py#L14-L27) y [tablas de cobertura](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/integracion_c023.py#L40-L54). E05 muestra que un intervalo sin métrica y otro con métrica nula producen el mismo `None`. Una combinación no aplicable también puede acabar sin valor. La función declara que entrega una vista reducida. El riesgo aparece si se usa esa vista como fuente única para explicar pérdidas.

E03 reconstruyó manualmente cinco fechas con cuatro observaciones disponibles de TK, tres de NY y sólo dos comunes. Hay que conservar por separado `N_agenda`, `N_aplica`, `N_completa`, `N_def` y `N_par`. Una permutación de filas o un segundo vínculo P100 no puede cambiar esos recuentos.

**Aceptación.** C02 debe preservar estados y relaciones para que C04 pueda unir agenda, vínculo, cobertura, métrica y motivo. En C04 materializar vistas disponibles y emparejadas con pérdidas por causa y fecha, incluyendo los tres tipos de ausencia. No se exige que C02 produzca el informe estadístico completo para iniciar el piloto.

## R10 a R12 · BAJO · Límites y reproducibilidad

**R10 · T05.** [medicion_c02.py, línea 55](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/medicion_c02.py#L55). Para un nivel de 10¹⁶ ticks y un cambio de un tick, B06 obtiene `RV_log=0` por cancelación entre logaritmos. La referencia decimal a 55 dígitos da aproximadamente 10⁻³². Es un extremo del dominio entero permitido, ajeno a la escala habitual del par y menor que la tolerancia absoluta del contrato. Evaluar `log1p((c−prev)/prev)` para cambios pequeños y una rama estable para cambios grandes. Aceptar si la variación de un tick permanece positiva y se conserva la paridad en el rango normal.

**R11 · T14.** [estadistica_c023.py, 6–12](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/estadistica_c023.py#L6-L12). E02 obtiene infinito al interpolar la mediana de −10³⁰⁸ y 10³⁰⁸. Ambos valores son finitos. El resultado matemático es cero. Queda fuera de las magnitudes C02 típicas. Aplicar interpolación estable por signos y validar la salida o acotar explícitamente el dominio. Aceptar al obtener cero o un rechazo documentado, conservando E01.

**R12 · Reproducción continua.** Inspección de [c021-calendario.yml, 3–22](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/.github/workflows/c021-calendario.yml#L3-L22), [c022-medicion.yml, 3–23](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/.github/workflows/c022-medicion.yml#L3-L23), [c023-integracion.yml, 3–24](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/.github/workflows/c023-integracion.yml#L3-L24) y [test.yml, 1–14](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/.github/workflows/test.yml#L1-L14). Los filtros especializados omiten algunas dependencias, como cambios aislados del CSV de referencia o del código heredado. El flujo general sí se inicia en cada envío, con descarga completa y Python 3.12 flotante.

**Aceptación.** En una intervención posterior revisar filtros, fijar el entorno reconstruible y comprobar que los flujos aislados reaccionan a cada dependencia pertinente sin traer datos. Se verificaron logs de éxito. La ejecución general no constituye un ensayo disperso de esta auditoría. No se alteró ningún flujo.

## Mapa de decisión por causa

Se considera crítico un fallo que genera una medición falsa a partir de una fila de formato plausible. El nivel alto indica posibilidad de publicar resultados inválidos o de perder integridad y alcance ante fallos del proceso o entradas sin certificar. El nivel medio requiere completar controles o interfaces. El nivel bajo cubre extremos fuera de escala y mejoras de mantenimiento. El momento de resolución depende de la fase afectada.

| ID | Nivel | Evidencia | Decisión |
|---|---|---|---|
| R01 | Crítico | C09, C11 | Bloquea C03. Separar los campos antes de validar. |
| R02 | Alto | D05, P04 | Bloquea C03. Reconciliar calendario, relaciones y claves. |
| R03 | Alto | P05, P06 | Bloquea C03. Confirmar inventario y filas persistidas. |
| R04 | Alto | C13 | Bloquea C03. Verificar la copia efectivamente consumida. |
| R05 | Alto | C07, C14, P07, P10 | Bloquea C03. Vincular identidad, revisión, reloj y campos. |
| R06 | Medio | C04, P08 | Resolver custodia de temporales antes de C03. |
| R07 | Medio | D04 | Especificar la salida de fronteras antes de persistir el piloto. |
| R08 | Medio | E04, E08 | Exigir dominio en C02 y en las vistas posteriores. |
| R09 | Medio | E05 | Mantener información suficiente en C02. Publicar las vistas en C04. |
| R10 | Bajo | B06 | Robustecer RV_log o documentar rango numérico. |
| R11 | Bajo | E02 | Estabilizar la interpolación antes de los resúmenes. |
| R12 | Bajo | Lectura de cuatro flujos | Revisar cobertura de cambios y reproducibilidad de CI. |

Las 19 desviaciones se agrupan en R01–R11. R12 procede de lectura estática. Las pruebas de corrupción, sustitución de zona, pérdida de lotes y fallos de cierre se realizaron únicamente con entradas creadas para esta auditoría. No constituyen acusaciones sobre el proveedor ni sobre las jornadas ya archivadas.
