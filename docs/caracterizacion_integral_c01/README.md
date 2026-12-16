# C01 · Caracterización integral de sesiones del EUR/USD

**Diseño científico v1.0 · 15 de diciembre de 2026 · BID OHLC M1**  
[Informe científico en PDF](DICTAMEN_CIENTIFICO.pdf) · [Mandato original](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/C01_CARACTERIZACION_INTEGRAL_SESIONES.md) · [Revisión base](https://github.com/manuelrinconm/svm-forex-aperturas/commit/0433d16bd21963c488fe6c2668f727d4919bc8d1) · Rama `research/caracterizacion-sesiones`.

## Decisión y alcance de C01

La pregunta es cuánto se movió el precio, cuándo lo hizo, cuánto revirtió durante el trayecto y cuánto desplazamiento quedaba al final. **La unidad principal es una jornada de una plaza en su fecha civil local.** La misma serie BID puede servir a dos plazas a la vez. Los intervalos físicos compartidos se miden una vez y se vinculan con todas sus funciones.

Se conservan Tokio de 09:00 a 18:00, Londres de 08:00 a 17:00 y Nueva York de 08:00 a 17:00 en sus respectivos relojes. Cada jornada se describe hasta un hito internacional interior y hasta su propio cierre. Los tramos exclusivos y compartidos explican qué ocurre entre hitos. El tramo de Nueva York hasta el cierre de Londres coincide exactamente con el traslape Londres–Nueva York en todo el calendario de prueba.

| Estado | Alcance y evidencia |
|---|---|
| Verificado aquí | 1.043 fechas de lunes a viernes y 3.129 anclas de calendario de 2016–2019. Cotas y longitudes contrastadas en 8.420 secuencias artificiales. Compatibilidad del inicio cero en 156 casos, incluidos 12 a 30 minutos. |
| Antecedente | El informe maestro describe 6.998 sesiones completas de 7.044 previstas en 2016–2024. Es una cifra histórica del repositorio. C01 no volvió a medir esas sesiones. El [archivo histórico publicado después del encargo](https://github.com/manuelrinconm/svm-forex-aperturas/commit/bde4b301fa39dd3a2ef7c4c490a84cef8218d2e7) conserva cinco derivados. Se verificó su presencia en Git, sin leer filas de mercado. |
| Propuesta | Contrato temporal, variables, aislamiento, almacenamiento y resúmenes. C02 desarrollaría y probaría el sistema con datos artificiales. C03 requiere autorización separada. |
| Pendiente | Corte por bytes específico del piloto, reloj y recepción del proveedor, cobertura efectiva y distribuciones empíricas. |

No se ha leído una sola vela original en C01. El calendario cuenta minutos teóricos. No contiene evidencia sobre la actividad, la dirección o la calidad de las jornadas. El BID M1 no identifica la liquidez, el spread ni la hora de recepción real. Tampoco se crearon etiquetas, puntuaciones, modelos u operaciones.

## Qué se conserva de la investigación anterior

Se revisaron la [caracterización de jornadas](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/INFORME_MAESTRO_CARACTERIZACION_SESIONES.md), [V2](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/CALIFICACION_DESCRIPTIVA_V2.md), [V2.1](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/CLASIFICACION_ORDINAL_V2_1.md), su [auditoría](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/revision_v2_1/CONCLUSIONES.md) y [P01](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/FASE_PREDICTIVA_P01.md). El proyecto ya describe sesiones de nueve horas. La ampliación necesaria es separar horizontes, medir ambos sentidos, conservar toda la agenda y reconocer cuándo dos ventanas representan exactamente los mismos minutos.

| Componente revisado | Decisión técnica |
|---|---|
| [ancla](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/potencial_eurusd.py) y [sesiones](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/caracterizacion/auditar_datos.py) | Conservar horas locales y días de semana. Resolver cada cierre en su zona y comprobar duración en UTC. La suma fija de 540 minutos sirve de control histórico. |
| [medir y retrocesos](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/caracterizacion/caracterizar_sesiones.py) | Aprovechar geometría de cierres, longitud mínima, permanencia y episodios. Añadir última ocurrencia, empates y cotas bilaterales incluso con cierre igual a apertura. |
| [ventanas](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/caracterizacion/perfiles_sesion.py) y [objetivo](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/caracterizacion/preparar_aperturas.py) | Referencia para el índice cero de una serie recortada. El primero usa el cierre anterior en índices interiores. El segundo exige exactamente 30 barras. No utilizar el filtro de historia previa de P01. |
| [V2](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/caracterizacion/calificar_sesiones_v2.py) y [V2.1](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/caracterizacion/clasificar_calidad_v2.py) | Reutilizar controles algebraicos y claves. La mediana de 511 comienzos de 30 minutos en 540 difiere conceptualmente del primero. Dejar fuera los percentiles, la clasificación ordinal, los cortes y la selección de inicios. |

La medida de conservación de C01 compara el cierre con la excursión desde la apertura. La forma histórica de V2 compara magnitud con retroceso. Sólo se coteja esta última en pruebas de compatibilidad.

## Documentos y reproducción

| Entregable | Contenido |
|---|---|
| [Calendario y horizontes](CALENDARIO_Y_HORIZONTES.md) | Horas, UTC, DST, cortes, fases, traslapes y agenda. |
| [Diccionario y definiciones matemáticas](DICCIONARIO_METRICAS.md) | Ecuaciones, unidades, límites de identificación, ejemplos y casos frontera. |
| [Esquema de datos](ESQUEMA_DATOS.md) | Claves, formatos, integridad, prefijos, cobertura y manifiesto. |
| [Protocolo descriptivo](PROTOCOLO_DESCRIPTIVO.md) | Denominadores, perfiles, dependencia, comparaciones y sensibilidad. |
| [Plan de pruebas](PLAN_PRUEBAS.md) | Comandos, resultados comprobados y criterios de aceptación pendientes. |
| [Hoja de ruta](HOJA_DE_RUTA.md) | Primera actividad C02.1, permisos, entregables y costes. |
| [Referencias](REFERENCIAS.md) | Fuentes científicas, horarias y de ingeniería. |
| [Calendario CSV](ANEXOS/calendario_2016_2019.csv) · [Control JSON](ANEXOS/control.json) · [Verificador](ANEXOS/verificar_diseno.py) | Fechas previstas y comprobaciones sin datos de mercado. |
| [SHA256SUMS](SHA256SUMS) | Huellas de todos los archivos de esta carpeta, excepto el propio manifiesto. |

Desde esta carpeta se verifica la publicación con `sha256sum -c SHA256SUMS`. Los comandos para replicar las comprobaciones figuran en el plan. La revisión de referencia es `0433d16bd21963c488fe6c2668f727d4919bc8d1`. Las huellas de los documentos de continuidad externos quedan en el historial de Git.

## Continuidad del proyecto

**Siguiente actividad candidata C02.1.** Implementar el calendario puro y sus pruebas de aceptación, sin lector de precios. Comenzar por [la primera tarea de la hoja de ruta](HOJA_DE_RUTA.md). La numeración C01–C05 sigue siendo provisional.

Se mantienen [P05](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/revision_predictiva_p05/README.md), [P06.2](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/P06_2_RESULTADO_PILOTO.md), [P06.3A](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/P06_3A_RESULTADO_VIABILIDAD.md) y el [encargo P07](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/P07_INVESTIGACION_NUEVAS_SENALES.md). P07 queda aplazado en esta ruta. P06.3 completa sigue pendiente y fuera de prioridad. P05.5 y P06.4 continúan bloqueadas. La reserva de 2025–2026 permanece cerrada. C01 no concede permisos de lectura histórica, entrenamiento, predicción, calificación, backtesting, operación ni fusión.
