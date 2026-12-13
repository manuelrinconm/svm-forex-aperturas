# Calificación experimental v1 — 12 diciembre 2026

## Alcance y decisiones
Se utiliza exclusivamente la salida de perfiles v1.0.1, hash auditado 77f41f977529ed9636dca7e630cdb4b9d6dd2517710bb0ccdde26f943448ec15, 2016–2024. Sin reserva, entrenamiento, órdenes ni nueva lectura del BID. Se conserva el perfil multidimensional. Se elige a=P75 de d, b=P25 de m y r=P50 de k de la rejilla común de 2016–2019 (ventanas con d>0). Son criterios ilustrativos, no umbrales óptimos ni valores operativos. Seis horizontes de 5, 10, 15, 30, 60 y 120; no se puntúa el control 540, que solo tiene una ventana por sesión.

Para cada sesión y horizonte, N=541-h, Q=número de ventanas con d>=a y d>0, J=número que además tiene m<=b, K=número que cumple magnitud y k>=r.
- Magnitud = Q/N.
- Retroceso controlado = J/Q.
- Continuidad = K/Q (avance distribuido, no necesariamente consecutivo).
- Frecuencia = J/N. Identidad frecuencia=magnitud*retroceso cuando Q>0. No sumar las cuatro ni interpretarlas como independientes.
- Si Q=0, retroceso y continuidad ausentes; magnitud y frecuencia cero.
- Se conservan conteos, frecuencia con k, cotas OHLC y frecuencia con a=P50 o b=P50 por separado.

Cada valor bruto se convierte en percentil 0–100 frente a las sesiones de la misma plaza y horizonte de 2016–2019: 100*(n inferiores + 0.5*n iguales)/n válidas. Para retroceso y continuidad excluir referencias sin magnitud. Los empates reciben el mismo percentil, incluido cero; no significa porcentaje de éxito ni un cero de frecuencia equivale necesariamente a percentil cero. Las notas de referencia son dentro de muestra. Las de 2020–2024 usan referencia fija pero son retrospectivas, no validación ciega. Los valores brutos permiten comparar plazas con la rejilla común; percentiles por plaza no miden igualdad de magnitud absoluta.

## Ejecución verificada
Se ejecutó el código sobre los nueve NPZ adjuntos y comparación v1: 6998 sesiones, 41988 filas, 36 celdas agregadas de frecuencia coincidentes (tolerancia 1e-10). Tres pruebas sintéticas aprobadas en el entorno de análisis (mismo cuerpo de pruebas, importación local). Los archivos históricos permanecen fuera de Git. Reproducir:
```bash
outputs/.venv-perfiles/bin/python -m unittest discover -s tests -p 'test_calificar_sesiones.py' -v
outputs/.venv-perfiles/bin/python -m caracterizacion.calificar_sesiones --perfiles outputs/caracterizacion/perfiles_v1 --salida outputs/caracterizacion/calificaciones_experimentales_v1.csv
```

## Resultados retrospectivos 2020–2024
3887 sesiones por horizonte. Medias de frecuencia de ventanas (porcentajes), cota inferior/superior intravela y porcentaje de sesiones con J=0:
| h | frecuencia | cota inferior | cota superior | J=0 |
|---|---:|---:|---:|---:|
|5|8.772|0.000|0.136|0.026|
|10|5.843|0.006|0.517|0.077|
|15|4.820|0.120|0.750|0.900|
|30|3.822|0.681|1.071|9.287|
|60|3.519|1.306|1.463|27.914|
|120|3.306|1.702|1.778|53.177|

En 5 minutos, cero casos garantizados con la cota intravela conservadora. No afirmar oportunidad de ejecución sobre el resultado de cierres. En 120 minutos, más de la mitad de las sesiones tiene frecuencia cero con este corte, pérdida de discriminación. Spearman entre percentiles de frecuencia a 5 y 120 minutos aproximadamente cero; entre 30 y 60, 0.59. La sensibilidad al cambiar a por P50 es 0.412–0.730 (Spearman de frecuencias brutas según h); al cambiar b por P50 es 0.607–0.940. Incorporar k>=P50 a J apenas altera el orden (0.994–0.997), no demuestra ausencia de valor incremental con otros cortes o medidas.

Medianas del percentil de frecuencia por año (tres plazas conjuntamente, referencias específicas):
| año |5|10|15|30|60|120|
|---|---:|---:|---:|---:|---:|---:|
|2020|63.9|49.6|45.9|46.1|42.9|29.6|
|2021|41.3|49.2|54.0|59.6|58.5|60.7|
|2022|73.6|49.6|43.2|40.7|37.7|29.6|
|2023|58.2|54.9|61.0|56.8|54.4|41.1|
|2024|33.9|49.6|56.8|60.4|60.7|55.1|

Ejemplo real elegido retrospectivamente por alto percentil de frecuencia de Londres h=30: 2024-07-29. 109/511 ventanas cumplen d>=7.3 pips y m<=2.7 pips; 133/511 alcanzan magnitud. Percentiles magnitud 32.21, retroceso 98.65, continuidad 97.20, frecuencia 100. Cotas intravela 41/511 y 43/511. En 5 minutos el percentil de frecuencia de la misma sesión es 3.38. No es recomendación operativa ni ejemplo representativo.

## Dictamen experimental y revisión independiente
No aprobar una nota global, etiqueta binaria ni estos cortes como calificación definitiva. Revisar: alternativas sin cortes (perfil conjunto o dominancia parcial), empates y condicionamiento con denominadores pequeños; sensibilidad al orden OHLC, solapamiento y ventanas disjuntas; estabilidad por año, régimen y plaza; N1 piloto de 39 réplicas no confirma ventaja y no incluye k, N2/N3 pendientes. Examinar si conviene mantener un vector y si el eje k aporta algo independiente. Exigir definición de calidad ligada a la pregunta científica, no a rentabilidad ni a predicción. No usar reserva 2025–2026 para elegir la metodología. No realizar backtesting ni entrenamiento. Siguiente paso: revisión crítica independiente de esta primera versión, antes de seleccionar o implementar una nota definitiva.
