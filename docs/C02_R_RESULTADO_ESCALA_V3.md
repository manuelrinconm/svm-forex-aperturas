# C02-R — Ensayo de escala v3: dos réplicas conformes

Revisión ejecutada: [35e6c40bbdac04ecfc6aca02e093c0893d6fe46d](https://github.com/manuelrinconm/svm-forex-aperturas/commit/35e6c40bbdac04ecfc6aca02e093c0893d6fe46d). [GitHub Actions](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49702180221): ambos jobs concluyeron success, réplica 1 (153101937194) y réplica 2 (153101936645). Sólo datos inventados, checkout disperso sin research, sin acceso a cotizaciones reales.

## Resultados verificados
- Entrada idéntica al ensayo original de Astra: 1.501.920 filas, 81.103.718 bytes, SHA-256 d528b484b6f54f868ad3835e8ee4c5929f9d84f144c2558c8ae6d92b05752781. Se declara dialecto CSV_PUNTO_VOL_ENTERO sin modificar los bytes.
- 1.043 fechas laborables, 6.258 jornadas de escenario (no independientes), 60.494 vínculos, 27.481 intervalos físicos y métricas, 134.398 episodios, 8.344 fronteras, 0 incidencias. 28 archivos Parquet, 30.752.100 bytes.
- Comparación de resúmenes JSON extraídos de los logs: igualdad exacta de todos los campos, exceptuando tiempos y RSS. 28/28 hashes binarios iguales, 28/28 hashes lógicos iguales, mismo manifiesto, identidad de configuración e identidad de resultado.
- 16 archivos binarios de la versión original conservan exactamente su SHA-256: jornada, vinculo, episodio e incidencia en los cuatro años. Ocho archivos existentes cambiaron por versiones de intervalo y esquema/cálculo de métrica; cuatro archivos nuevos de frontera. Los recuentos originales se conservaron.
- Los 8.344 saltos y ajustes V/Q fueron cero para el patrón continuo original; no sustituye las regresiones con saltos no nulos de R07.
- Ambos ensayos verificaron tipos, filas, orden global de claves, relectura completa, recibo de manifiesto y eliminación de temporales.

| Control operativo | Réplica 1 | Réplica 2 |
|---|---:|---:|
| Generación (s) | 5,147 | 6,595 |
| Procesamiento/publicación con relectura previa (s) | 103,537 | 134,019 |
| Relectura adicional (s) | 12,221 | 14,942 |
| RSS máximo total (KiB) | 195264 | 195128 |

El ensayo original registró aproximadamente 57 s de publicación, en otra máquina y con menos controles. No constituye una comparación de velocidad controlada. El patrón artificial es regular y sin ausencias; no caracteriza el peor caso ni demuestra rendimiento histórico real. La comparación se realizó sobre los JSON de los logs, no sobre archivos Parquet descargados; el script de cada job sí releyó y verificó los archivos generados.

## Evidencia
- [Script de escala](revision_tecnica_c02_cierre/EVIDENCIAS/escala_v3.py)
- [Réplica 1](revision_tecnica_c02_cierre/EVIDENCIAS/escala_v3_replica1.json)
- [Réplica 2](revision_tecnica_c02_cierre/EVIDENCIAS/escala_v3_replica2.json)
- [Comparación](revision_tecnica_c02_cierre/EVIDENCIAS/comparacion_escala_v3.json)
- [Comparador reproducible](revision_tecnica_c02_cierre/EVIDENCIAS/comparar_escala.py)

## Continuidad
Siguiente paso: auditoría independiente C02-R2 sobre la revisión anterior conforme al [encargo de cierre](C02_REVISION_CIERRE_ASTRA.md). Los 179/179 tests generales y 35/35 específicos ya constan en [correcciones R07–R12](C02_R_CORRECCIONES_R07_R12.md). C03 bloqueada hasta dictamen favorable, autorización explícita, ratificación de reloj provisional, certificación de gramática y fuente segregada. R05 sigue pendiente en el alcance de custodia histórica; R09 conserva pendientes de C04. Reserva 2025–2026 intacta. No se ha entrenado, calificado, predicho ni realizado backtesting.
