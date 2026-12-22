# R17.0-A3.1 — Cotejo UTC preparado (pendiente de controles reales)

> **Cambio de plan posterior:** Manuel decidió no descargar controles y convertir provisionalmente los CSV existentes. Esta prueba queda APLAZADA, no aprobada. Usar [R17.0-A3P](R17_0_A3P_CONVERSION_EET_PROVISIONAL.md) para el siguiente paso. Se conserva el protocolo de cotejo como opción futura para certificar UTC.

> **Actualización de almacenamiento (21-12-2026):** Manuel trasladó la biblioteca original a `C:\Estrategia SVM Quant\Datos\Pares de divisas` (WSL: `/mnt/c/Estrategia SVM Quant/Datos/Pares de divisas`). Se sustituye la ruta OneDrive de los comandos vigentes, sin cambiar los hashes ni la identidad esperada de los 14 CSV. Antes de A3.1, comprobar desde la nueva carpeta `sha256sum -c "$HOME/auditoria_forex/R17_0/SHA256SUMS.txt"`; Manuel aportó la salida completa de la terminal WSL: 14/14 archivos OK (todos los pares, BID y ASK); verificación SHA-256 posterior al traslado PASS según evidencia aportada. Se conservan los resultados A1/A2; no repetir escaneo. Carpeta hermana de controles propuesta: `/mnt/c/Estrategia SVM Quant/Datos/Control UTC R17` (no se presupone creada). Los informes y repositorio del HOME de WSL se mantienen.

Fecha 2026-12-21. A3.0 PASS acotado de revisión de A2; A3.1 NOT_RUN con datos reales. Manuel solicitó continuar. Sin adquisición por el asistente, sin reemplazar los 14 archivos ni abrir gates científicos.

## Exportaciones de control por el propietario

Misma pantalla de exportación JForex utilizada para los originales, EUR/USD, 1 Min, BID, OHLCV, mismo filtrado/proveedor/precisión, CSV, zona de los timestamps explícitamente UTC o GMT (no sólo inicio de día). Guardar captura de la configuración. No se verifica el linaje únicamente con el nombre del archivo. Mantener cada sesión UTC desde 00:00 hasta 23:59 incluida; la siguiente medianoche queda fuera. Seis archivos, renombrar conservando datos intactos, en `/mnt/c/Estrategia SVM Quant/Datos/Control UTC R17`, separado de los originales:

- `EURUSD_BID_M1_UTC_2006-03-29.csv`
- `EURUSD_BID_M1_UTC_2007-03-14.csv`
- `EURUSD_BID_M1_UTC_2016-03-16.csv`
- `EURUSD_BID_M1_UTC_2024-01-17.csv`
- `EURUSD_BID_M1_UTC_2024-07-17.csv`
- `EURUSD_BID_M1_UTC_2024-10-30.csv`

Encabezado aceptado: Time (GMT),Open,High,Low,Close,Volume o Time (UTC),Open,High,Low,Close,Volume (BOM permitido). Timestamps yyyy.mm.dd HH:MM:00; coma decimal ambigua como A1 o punto decimal inequívoco sin comillas. Si el exportador genera otro formato no editar los originales ni forzar interpretación: remitir únicamente encabezado/configuración para adaptar y auditar. No descargar la biblioteca completa de nuevo.

## Cotejador

`research/R17_0_A3/cotejo_utc.py` commit 9a713a498b01cb083d6beed1b7fd3123a3030b90, SHA256 `41ff348b558d83540c0f24baf8189adcb730b4fe2c253ea969aa8f68623f1c8b`. Dependencia A1 exacta SHA256 a3bc80f874a30a9bf722140a46eed487e24227c4a4a618480bf0c31660db518b. Nueve pruebas sintéticas PASS en Python 3.12.16 (tres hipótesis, desplazamiento de un minuto, falta/diferencia de precio, cuarentena, empate, formatos, encabezado/fecha/duplicados e identidad original). Código publicado cotejado byte a byte con el ensayado. Ningún dato de control real procesado.

Hipótesis: fijo +120 min; horario civil Europe/Helsinki; +120/+180 según DST America/New_York. Desplazamiento por timestamps UTC, diagnóstico adicional -1/0/+1 min; tres reglas por tres desplazamientos. Sólo OHLC exactos usando Decimal y exclusión de toda fila A2 ambiguamente interpretable, incluidas ambigüedades sólo de volumen. Se exige por diseño 1440 registros UTC únicos correctamente interpretados para cada jornada, cada uno concordando exactamente con una fila original, y una sola hipótesis exacta de desplazamiento 0 entre las nueve: SIX_DATE_UNIQUE_ZERO_SHIFT_MATCH. La exigencia de cobertura estricta es una decisión conservadora del diseño, no prueba de cobertura ordinaria del mercado. Si hay huecos, ambigüedad, empate, discrepancias o solo ajuste +/-1, UTC_UNRESOLVED; investigar antes de proceder. Cualquier encabezado, formato o identidad inválida detiene ejecución. Se calcula SHA256 de EURUSD BID completo, cotejado con el manifiesto fijo A1; sólo se decodifican timestamps objetivo en fechas de control anteriores a 2025. Sólo se escribe JSON agregado con hashes y conteos, nunca precios. No hay conversión masiva.

Un match de las seis fechas no determina por sí solo una regla provada para todos los años ni demuestra semántica de apertura de vela o independencia del proveedor. Revisar captura de configuración, confirmar semántica y plan de transiciones/anomalías por año antes de certificar. A4 sigue bloqueado. Mantener GEOM_R50 congelado, B1/B independiente; 2025–26 sólo integridad, no entrenamiento ni backtest.

## Ejecución WSL después de exportar (requiere Python 3.11+ y zonas IANA locales)

```bash
work="$HOME/auditoria_forex/R17_0"
repo="$HOME/proyectos/svm-forex-aperturas"
ctrl="/mnt/c/Estrategia SVM Quant/Datos/Control UTC R17"
mkdir -p "$work" "$ctrl"
git -C "$repo" fetch origin research/caracterizacion-sesiones &&
git -C "$repo" show 9a713a498b01cb083d6beed1b7fd3123a3030b90:research/R17_0_A3/cotejo_utc.py > "$work/cotejo_utc.py" &&
git -C "$repo" show 35e0c44bf0dc4270fe13befd21eada7d11d0597d:research/R17_0_A1/piloto_csv.py > "$work/piloto_csv.py" &&
printf '%s\n' "41ff348b558d83540c0f24baf8189adcb730b4fe2c253ea969aa8f68623f1c8b  $work/cotejo_utc.py" "a3bc80f874a30a9bf722140a46eed487e24227c4a4a618480bf0c31660db518b  $work/piloto_csv.py" | sha256sum -c - &&
python3 "$work/cotejo_utc.py" --self-test &&
python3 "$work/cotejo_utc.py" --source "/mnt/c/Estrategia SVM Quant/Datos/Pares de divisas" --controls "$ctrl" --output "$work/informe_A3_1_$(date +%Y%m%d_%H%M%S).json"
```

Devolver sólo informe agregado y captura de configuración (no precios); si falla, terminal y encabezados sin filas de precios.
