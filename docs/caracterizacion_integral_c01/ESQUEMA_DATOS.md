# Estructura de datos e integridad · C01

## Aislar la fuente antes de interpretar precios

La fuente de [P01](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/FASE_PREDICTIVA_P01.md) es un CSV local de BID M1. El código contiene los datos de identificación de **un prefijo de 2016–2024**, con 198.495.104 bytes y SHA-256 `77f41f977529ed9636dca7e630cdb4b9d6dd2517710bb0ccdde26f943448ec15`. Ese prefijo incluye años fuera del piloto. No se ha abierto ni verificado el archivo original en C01.

El [contraste parcial P05.0](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/P05_0_RESULTADO_PARCIAL.md) no distinguió un desfase fijo de UTC+2 del horario de Helsinki en las fechas cotejadas. La [ratificación histórica](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/docs/P05_0_RATIFICACION_RETROSPECTIVA.md) tiene alcance retrospectivo. Mantener `zona=Europe/Helsinki`, `sello=inicio`, `reloj_confirmado=false` y `recepcion_historica_confirmada=false` como supuestos provisionales, sujetos a ratificación específica para C03.

**Requisito del piloto.** Antes de abrir el origen debe existir un fichero segregado e inmutable o un manifiesto autorizado de los primeros B bytes con su SHA-256, cabecera, final de registro íntegro, procedencia y límites UTC exclusivos del piloto. El intervalo permitido propuesto es `[2016-01-01T00:00Z,2020-01-01T00:00Z)`. Si existen filas anteriores al inicio se requiere una fuente ya aislada o un rango de bytes exacto con cabecera aparte. No estimar el corte por el tamaño total.

Si falta B o su huella, detenerse y pedir un corte certificado al custodio. No buscar la frontera con `readline` sobre el archivo mixto, ni calcular el hash del archivo completo. La [función antigua](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/caracterizacion/perfiles_sesion.py) exige el periodo completo y el [auditor histórico](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/caracterizacion/auditar_datos.py) comprueba la fecha después de leer la línea. Ninguno debe invocarse como aislador del piloto.

**Límite concreto de fecha.** Bajo la hipótesis de Helsinki, el 1 de enero de 2020 a las 01:59 locales todavía es 31 de diciembre de 2019 a las 23:59 UTC. Las 02:00 locales ya están excluidas. La fecha del proveedor por sí sola no define la partición.

## Lectura acotada y población íntegra

Este pseudocódigo define un componente futuro. Sólo se ejecutaría bajo permiso C03 y con un origen de sólo lectura bajo custodia. El proceso no debe recibir una ruta a la reserva cuando exista una copia segregada.

    Validar permiso, rango, identidad y manifiesto antes de abrir
    Abrir binario sin búfer ni lectura anticipada, fijar posición inicial
    Mientras falten bytes autorizados
        Leer como máximo min(restantes, 1 MiB) y exigir avance
        Actualizar SHA-256 y copiar a archivo temporal privado
    Verificar posición, tamaño, SHA-256 y registro final sin leer un byte más
    Cerrar origen y analizar sólo la copia verificada
    Exigir sello en dominio UTC y orden no decreciente
    Agrupar por minuto UTC y consolidar incidencias
    Cruzar desde la agenda completa y calcular cobertura por intervalo
    Publicar de forma atómica sólo tras validar el conjunto
    Limpiar copia temporal también en caso de error

El lector valida cabecera, separador, precisión decimal exacta y alineación al minuto. Resolver cada sello local por ambos valores de `fold` y conservar los candidatos UTC que regresan a la misma hora local. Exigir un único instante distinto. Un sello ausente, ambiguo, inexistente, desordenado o fuera del dominio bloquea la ejecución. No se corrige desplazando una hora. Un cambio de interpretación origina otra versión y una nueva revisión.

| Incidencia en un minuto localizable | Tratamiento primario |
|---|---|
| Ninguna fila | Ausente. No rellenar ni suponer cierre semanal. |
| Filas válidas idénticas en ticks | Un minuto válido. Contar las repeticiones adicionales. |
| Conflicto o cualquier OHLC inválido | Un minuto inválido incluso si otra fila parece correcta. Anotar todos los motivos. |
| Salto entre cierres y aperturas válidos | Conservar ambas barras y medir el salto. |
| Barra plana válida | Conservar. No identifica si hubo actividad o interrupción. |

Para cada ventana aplicable exigir `n = validos + invalidos + ausentes`. La política primaria exige `validos=n`. Calcular cada ventana por separado. Un hueco en la tarde no invalida un prefijo completo de la mañana. No adelantar el cierre para obtener una jornada completa.

## Modelo relacional de la jornada

Almacenar localmente en Parquet tipado, particionado por versión de ejecución y año de la fecha D. JSON para el manifiesto y CSV UTF-8 para tablas agregadas de revisión. Relojes como `timestamp[us, UTC]`, fechas como `date32`, cantidades en ticks como `int64`, duraciones y recuentos de minuto como `int32`. Usar identificadores de plaza TK, LD y NY. Todas las claves se entienden dentro de una ejecución inmutable `run_id`.

| Tabla | Clave y relaciones | Contenido mínimo |
|---|---|---|
| `jornada` | `D, plaza, escenario` | Zona IANA, T, E, desfases inicial y final, día ISO, estado festivo y fuente, lunes y viernes. |
| `intervalo` | `inicio_utc, fin_utc` | Par único en la fuente y reloj fijados. n, válidos, inválidos, ausentes, duplicados, hueco máximo, estado y versión de medición. |
| `vinculo` | `D, escenario, sujeto, funcion` | Sujeto plaza, par ordenado o conjunto de plazas. FK al intervalo si aplica. Hito previsto, fracción, minutos desde T y motivo si no aplica. |
| `metrica` | FK única a intervalo | Una fila exclusivamente para cada intervalo completo. Campos del diccionario, razones y causas de nulidad. |
| `episodio` | FK a intervalo, sentido, ordinal | Índices inicial, de profundidad, último, recuperación, profundidad en ticks y censura. |
| `incidencia` | `minuto_utc, motivo` | Conteo de filas y banderas. Los motivos pueden coexistir sin multiplicar el minuto. |
| `resumen` | `escenario, grupo, funcion, metrica, poblacion, estadistico` | Valor, unidad, denominadores, versión, pares, réplicas válidas y límites si proceden. |

Funciones identificables `COMPLETA`, `PARCIAL`, `C30`, `P25`, `P50`, `P75`, `P100`, `INTERSECCION` y `FASE_01` a `FASE_05` en orden cronológico para esta agenda. Los escenarios `BASE` y `LD16` son claves distintas de los vínculos, nunca copias de métricas idénticas. En intersecciones y fases se usa como referencia temporal el inicio del propio tramo. En vínculos de plaza se usa T.

## Integridad, nulos y reproducción

**Ejemplo de unión.** Para el 18 de marzo de 2019, `NY/PARCIAL`, `LD+NY/INTERSECCION` y `LD+NY/FASE_04` de BASE apuntan al intervalo UTC 12:00–17:00. La fila de mediciones, si está completa, es única. El completo de NY y su P100 apuntan al intervalo 12:00–21:00. Si faltara 18:01 UTC, ambos últimos quedarían incompletos sin afectar al parcial.

`NO_APLICA` se conserva en el vínculo sin clave de intervalo. Para ventanas aplicables, `SIN_FILAS` indica que todos los minutos están ausentes, `INCOMPLETA` que hay alguna fila pero falla la cobertura estricta y `COMPLETA` que es íntegra. El motivo de una métrica nula dentro de una ventana completa es `SIN_SIGNO` o `DENOMINADOR_CERO` según la fórmula. En episodios, `CENSURA_FINAL` explica la recuperación desconocida. Prohibir NaN, infinitos y centinelas numéricos en las salidas nuevas.

**Exactitud.** Conservar numerador y denominador de las razones mediante las columnas enteras de origen. Derivar proporciones, logaritmos y raíces en float64. Calcular diferencias, sumas y cuadrados con enteros de precisión suficiente y comprobar capacidad de almacenamiento antes de convertir a int64. Excederla exige detener y versionar el esquema. Los cálculos no usan valores redondeados de las tablas.

El manifiesto fija identidad del conjunto, permiso y alcance, revisión del código, configuración, períodos UTC, bytes y huellas de las entradas, convención del proveedor, hashes TZif, entorno, claves, cronología, incidencias, conteos y hash de cada salida. Registrar semilla y versión del generador cuando se remuestree. Aislar tiempos de ejecución del contenido científico.

Ordenar las tablas por clave antes de exportar. Comparar hashes binarios en la misma pila fijada. Entre pilas, cotejar claves, nulos y enteros exactos, y flotantes con tolerancias absolutas y relativas de 10⁻¹². No sobrescribir una ejecución. Excluir de Git los precios, filas individuales, rutas privadas y credenciales. Los anexos de C01 contienen sólo calendario y comprobaciones artificiales.
