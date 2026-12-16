# Plan de pruebas y evidencia sintética · C01

## Comprobaciones que ya se ejecutaron

[Verificador auxiliar](ANEXOS/verificar_diseno.py) · [Resultados](ANEXOS/control.json) · [Calendario de referencia](ANEXOS/calendario_2016_2019.csv). Entorno de referencia Python 3.12.16, tzdata 2026.6 e IANA 2026f, NumPy 2.3.5. Se usaron copias verificadas de los módulos del [commit base](https://github.com/manuelrinconm/svm-forex-aperturas/commit/0433d16bd21963c488fe6c2668f727d4919bc8d1) y secuencias matemáticas inventadas. El verificador no acepta una ruta de cotizaciones.

| Control | Resultado comprobado |
|---|---|
| Agenda | 1.043 fechas y 3.129 anclas idénticas a `ancla`. Tres combinaciones de duraciones. Contacto sin traslape, hitos exteriores y dos horas de Londres no unívocas tratados como se esperaba. |
| Cotas | 20 OHLC coherentes sobre los niveles 1, 2 y 3. Para longitudes 1 a 3 se comprobaron 8.420 secuencias y 65.640 combinaciones de órdenes de extremos, con multiplicidad. Se verificaron D, U, longitud mínima y traslación. |
| Código existente | `ventanas` en inicio cero coincidió en 156 secuencias, 13 duraciones de 1 a 540 minutos. `objetivo` coincidió en 12 de esos casos a 30 minutos, incluidos signos y reglas de cero. |
| Repetición | Dos ejecuciones con contraste heredado dieron CSV y JSON idénticos byte a byte. Una tercera sin módulos heredados produjo el mismo CSV. |

Desde la raíz del proyecto, en el entorno indicado y con directorios de destino nuevos, usar los siguientes comandos. El primer comando verifica los bytes publicados. La segunda modalidad, sin `--legado`, no necesita NumPy ni importa el proyecto.

    D=docs/caracterizacion_integral_c01
    (cd "$D" && sha256sum -c SHA256SUMS)
    PYTHONPATH=. python3 -B "$D/ANEXOS/verificar_diseno.py" --legado --salida /tmp/c01-con
    python3 -B "$D/ANEXOS/verificar_diseno.py" --salida /tmp/c01-solo
    cmp "$D/ANEXOS/control.json" /tmp/c01-con/control.json
    cmp "$D/ANEXOS/calendario_2016_2019.csv" /tmp/c01-solo/calendario_2016_2019.csv

Otra versión de Python o de las zonas modifica el registro de entorno y exige explicar las diferencias. La enumeración no verifica la calidad del proveedor, el lector futuro, toda la suite del repositorio ni trayectorias históricas.

## Pruebas necesarias para C02

Propuesta para la implementación futura. Cada fila se convierte en un grupo de pruebas automáticas con valores esperados independientes del módulo probado. Las comprobaciones auxiliares anteriores sirven de referencia y no acreditan que C02 esté construido.

| ID | Caso y resultado exigido |
|---|---|
| T01 | Agenda 2016–2019 sin precios. 1.043 fechas, 3.129 jornadas, 6.258 vínculos principales, 5.215 fases y 2.086 intersecciones positivas. Conservar además 1.043 relaciones TK–NY vacías. |
| T02 | El 8, 11 y 29 de marzo y 1 de abril de 2019 los traslapes LD–NY duran 240, 300, 300 y 240 minutos. El 25 y 28 de octubre y 4 de noviembre duran 240, 300 y 240. |
| T03 | Londres 2019-03-31 01:00 inexistente y 2019-10-27 01:00 ambigua. Rechazar ambas. Resolver correctamente Japón UTC+9, lunes, viernes y año bisiesto. |
| T04 | Incluir T y E menos un minuto, excluir E. Excluir H del prefijo. H=T, H=E y H exterior dan `NO_APLICA`. Intervalos contiguos carecen de intersección positiva. Verificar alias P100 y NY parcial. |
| T05 | Repetir todas las figuras del diccionario. Probar máximos repetidos, primera y última barra extremas, ambos extremos en una barra, plano, d=0 no plano, cierres constantes con mechas y recuperación censurada. |
| T06 | Para `p'=p+k` admisible, cambiar sólo niveles absolutos y recalcular RV_log. Para `p'=K−p` intercambiar alto y bajo, A y B, GH y GL, D y U e índices. Negar Δ, s, balance y velocidad neta. |
| T07 | Con reflexión válida conservar d, V, Vmin, Q, eficiencia y conservación cuando existan. RV_log depende del nivel. No imponerle simetría ni invariancia aditiva. |
| T08 | Dos barras con salto. Verificar ajuste de V y Q al concatenar y el uso de la apertura propia al aislar la segunda. Modificar precios después de cada hito y exigir prefijos idénticos. |

La prueba con traslación se aplica a enteros positivos sin desbordamiento. Comparar todos los campos identificables antes y después de las transformaciones. En T07 la posición pasa a 1−pos.

## Acceso, paridad y aceptación posterior

| ID | Prueba y criterio pendiente |
|---|---|
| T09 | Archivo artificial con bytes centinela al final. Instrumentar cada lectura física. Probar corte correcto, hash erróneo, truncamiento, fila partida y falta de manifiesto. La última posición leída jamás supera B. Sin manifiesto no se abre el origen. |
| T10 | Origen Helsinki con marcas artificiales a 01:59 y 02:00 locales de 2020-01-01. Comprobar por separado la frontera UTC con un simulador aislado. En el ensayo de lectura acotada la segunda fila se sitúa detrás del centinela y queda sin leer. |
| T11 | Duplicado idéntico, conflictivo, precio no decimal, cero, exceso de precisión, máximo bajo el cierre, sello inválido y fila fuera de orden. Invertir el orden de duplicados no cambia la decisión. Diferenciar errores locales de fallos globales. |
| T12 | Borrar una barra en el minuto 31 y conservar C30. Borrar una compartida e invalidar cada intervalo afectado, conservando una sola incidencia física. Ausencia total, viernes corto y festivo no se eliminan. |
| T13 | Verificar enteros y nulos exactos, denominadores cero, precisión, idempotencia, orden de claves, escrituras interrumpidas, rechazo de sobrescritura y detección de hashes distintos. |
| T14 | Reproducir cuantiles tipo 7 a mano con n=0, 1, 2 y empates. En remuestreo, cada copia de una fecha conserva plazas y máscaras. Hacer fallar una duplicación por alias. |
| T15 | Comparar con `ventanas(b,n)[0]` sobre cada recorte artificial y con `objetivo(b)` sólo a n=30. Comprobar casos con s=0 y nulos. Nunca usar el inicio móvil interior para una fase con salto. |

**Paridad histórica futura.** Después de autorizar C03, comparar por fecha, plaza y T las ventanas C30 con 30 minutos válidos, sin exigir las 120 previas. Usar sólo un extracto P01 permitido del piloto. Contrastar signo y d, ambas cotas y el control de forma descrito en el diccionario. Para 540 comparar la intersección con la caracterización anterior. Exigir exactitud en ticks, tolerancia 10⁻¹² en razones y conciliación de las claves que falten en cada lado. Sin extracto autorizado, declarar la paridad histórica pendiente. Ante discrepancia no explicada, detener el avance.
