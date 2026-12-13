# Control N1 — piloto descriptivo preespecificado

Siguiente fase del protocolo de perfiles v1.0.1, conforme al dictamen independiente, pp. 19–22. No define una calificación ni modifica la caracterización anterior.

## Diseño y límites
- Datos BID OHLC M1 2016–2024, mismas 6.998 sesiones y anclas. Aislar prefijo auditado y comprobar SHA-256 antes de calcular. No abrir reserva.
- N1 de cierres: por cada día UTC, dividir en bloques de minutos válidos contiguos. Por réplica y minuto seleccionar signo equiprobable independiente. Reflejar conjuntamente salto apertura-cierre previo y cuerpo cierre-apertura. El primer minuto de cada bloque parte de apertura; también se reinicia en medianoche UTC (ninguna sesión analizada cruza medianoche). Se conservan exactamente magnitudes de los retornos cierre-cierre dentro de bloque, cuerpos, ceros y calendario. Se genera una única trayectoria por día y réplica, compartida por plazas solapadas. No se fabrican máximos ni mínimos; las conclusiones solo aplican a cierres M1.
- Comparar los siete horizontes v1 (540 control) y la rejilla existente de tres cortes de d y m de 2016–2019, r=1. No seleccionar puntos después de ver resultados. Por cada celda, comparar proporción conjunta y frecuencia de magnitud; condicional = proporción con m<=b entre quienes ya alcanzan d>=a. Informar denominadores cero. Cada sesión tiene mismo peso dentro de un horizonte.
- Piloto de 39 réplicas, semilla 20261212 (PCG64 por defecto de NumPy); decisión de coste exploratoria, no precisión confirmatoria. Publicar media y percentiles empíricos 5/95 de réplicas y diferencia firmada en puntos porcentuales por año, plaza, horizonte y los dos periodos previos. Estos percentiles no son intervalos de confianza. La rejilla deriva de los datos reales, por lo que no se usa un p-valor de aleatorización; la prueba formal requerirá estadístico simétrico de soporte completo y más réplicas predefinidas.
- Si el perfil real y el nulo son similares, no se demuestra ausencia de estructura ni equivalencia. Si difieren, no se demuestra capacidad predictiva, causalidad, rentabilidad ni superioridad universal. N1 rompe la dependencia firmada; puede reflejar reversión, redondeo o características de cotización.

## Verificación
El algoritmo eficiente de máximos y mínimos ordenados se contrasta contra ventanas v1 en trayectorias sintéticas, por horizonte; prueba de huecos, reflejo, conteos y consolidación. La ejecución real debe reproducir exactamente los conteos/medias del CSV de comparación v1 en todas las celdas r=1 (tolerancia 1e-10), y los IDs auditados. Salida atómica.

## Ejecución
```bash
outputs/.venv-perfiles/bin/python -m unittest discover -s tests -p 'test_control_n1.py' -v
outputs/.venv-perfiles/bin/python -m caracterizacion.control_n1 --csv "$RUTA_BID" --auditoria outputs/caracterizacion/auditoria --perfiles outputs/caracterizacion/perfiles_v1 --salida outputs/caracterizacion/control_n1_piloto --replicas 39 --semilla 20261212
```

## Salidas
- control_n1.csv: comparación observada/nula, anual y por periodo, para cada punto d,m.
- manifiesto_n1.json: trazabilidad, conteos, semilla, rejilla, restricciones y celdas contrastadas.
- recuentos_replicas.npz: recuentos por réplica y grupo (fila 0 observada; último índice de b es denominador de magnitud).

## Después del piloto
Evaluar efecto y estabilidad anual, condicionar por magnitud, investigar k y ventanas disjuntas, complementar con N2/N3 y sensibilidad al reloj. Registrar contrastes formales y precisión antes de ejecutarlos. No confundir una frecuencia de perfil con puntuación de calidad. Sin backtesting ni entrenamiento.
