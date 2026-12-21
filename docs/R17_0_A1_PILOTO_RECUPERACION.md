# R17.0-A1 — Piloto de recuperación conservadora de los CSV JForex

Fecha: 2026-12-21 (Colombia). Estado: IMPLEMENTADO, pruebas locales PASS; ejecución en WSL sobre la nueva biblioteca PENDIENTE. Manuel decidió conservar los 14 archivos originales tal como están y autorizó iniciar el plan R17.0. Esto sustituye la recomendación de reexportar del [preflight anterior](R17_0_PREFLIGHT_DATOS_DUKASCOPY.md), no los hechos registrados allí. No autoriza entrenamiento, reetiquetado de reserva, gasto, ticks ni operación.

## Objetivo y método
- Usar los CSV íntegros de siete majors BID/ASK, M1, 2006–2026, según inventario original. No editar ni volver a descargar. Verificar los 14 SHA256 contra el manifiesto local y los valores reportados por Manuel el 21-12-2026 (anclados en el script).
- Piloto determinista de cinco bloques por archivo (0%, 25%, 50%, 75%, 98% de desplazamiento en bytes), alinear al comienzo de línea completa y hasta 10.000 filas/bloque por defecto; máximo nominal 700.000 filas. Es muestreo técnico de casos, no muestra aleatoria ni estimación representativa de aceptación global.
- Gramática explícita: después del timestamp, cinco números sin signo, cada uno compuesto de uno o dos tokens de dígitos ASCII separados por coma (entero o fracción decimal). Enumerar exhaustivamente particiones, sin inferir que la última columna es el único entero. Usar Decimal exacto, filtrar OHLC positivo y coherente y volumen no negativo. No imponer rangos históricos, precisión decimal, spread, continuidad ni observaciones cercanas para elegir.
- Clasificar cada fila: OHLCV único, OHLC único con volumen ambiguo, OHLC ambiguo, sin candidato válido, gramática no soportada, timestamp inválido o fila sobredimensionada. Unicidad sólo bajo la gramática declarada, no prueba correspondencia con el proveedor. No rellenar ni elegir candidatos ambiguos. Si aparecen otras gramáticas, investigarlas y congelar un nuevo protocolo antes de escaneo total.
- Reportar conteos de campos, años locales y cronología dentro de cada bloque (no entre bloques). Encabezado EET no equivale a UTC. C03 histórico usó Europe/Helsinki y timestamp de apertura de manera provisional; reproducirlo no acredita la zona de esta nueva exportación. No convertir ahora. En 2025–26 sólo diagnóstico técnico, sin precios exportados, etiquetas o modelos.
- Informe agregado JSON fuera de Git, sin cotizaciones; hash del script, bytes y offsets de bloques, SHA de bloques, hashes de crudos, conciliación de categorías. No convertir todavía a Parquet, sincronizar ni declarar certificado. Conservar registros no resueltos para fase A2 sin inventar valores.

## Implementación y verificación
- Código: [research/R17_0_A1/piloto_csv.py](../research/R17_0_A1/piloto_csv.py), commit 35e0c44bf0dc4270fe13befd21eada7d11d0597d.
- Python 3.12.16 local, sin dependencias externas. SHA256 del script: a3bc80f874a30a9bf722140a46eed487e24227c4a4a618480bf0c31660db518b.
- 10/10 pruebas PASS (ejemplos de formato del usuario y fixtures controlados): decimales de EURUSD y USDJPY, enteros, ambigüedad OHLC y sólo volumen, OHLC inválido, gramática y fecha inválidas, manifiesto, hashes, muestreo no solapado, conservación de bytes.
- Regresión técnica adicional de las primeras 25.000 filas del archivo histórico anterior EURUSD_M1_2019(1).csv disponible en scratch de reconstrucción C03: 25.000/25.000 OHLCV únicos bajo la gramática; 25.000 comparables con la regla de lectura C03 y paridad OHLC exacta en todos. No es muestra de los 14 CSV nuevos, no prueba cobertura, no evalúa señal y no valida el supuesto de zona horaria.
- Restricciones conocidas del piloto: no lee todas las filas numéricamente, no mide duplicados globales, no valida calendario/semántica, no publica datos, no certifica autenticidad de proveedor o licencia. SHA completo prueba identidad contra huella reportada, no autenticidad. Duración real en WSL no medida. Requiere Python >=3.11.

## Ejecución local en Ubuntu WSL
```bash
work="$HOME/auditoria_forex/R17_0"
repo="$HOME/proyectos/svm-forex-aperturas"
mkdir -p "$work"
git -C "$repo" fetch origin research/caracterizacion-sesiones &&
git -C "$repo" show 35e0c44bf0dc4270fe13befd21eada7d11d0597d:research/R17_0_A1/piloto_csv.py > "$work/piloto_csv.py" &&
echo "a3bc80f874a30a9bf722140a46eed487e24227c4a4a618480bf0c31660db518b  $work/piloto_csv.py" | sha256sum -c - &&
python3 "$work/piloto_csv.py" --self-test &&
python3 "$work/piloto_csv.py" --source "/mnt/c/Users/manue/OneDrive/Documentos/Datos/Pares de divisas" --manifest "$work/SHA256SUMS.txt" --output "$work/piloto_A1_$(date +%Y%m%d_%H%M%S).json"
```
No cambia la rama del checkout. Si falta el repositorio local o hay error de hash, detener y comunicar. El programa revalida todos los hashes antes de inspeccionar cada archivo; la lectura de ~6 GiB puede tardar varios minutos. Enviar consola/JSON agregado, nunca CSV. Si se ejecuta varias veces usar nombres de informe distintos.

## Gate de transición
1. 14/14 archivos coinciden exactamente con las huellas originales y piloto de cada archivo completado; todas las filas muestreadas contabilizadas. Cualquier hash incorrecto o fallo de lectura bloquea avance. El código no promueve una certificación aunque todos los casos sean únicos.
2. Evaluar tasas por archivo, año local y gramática; decidir explícitamente si procede A2 (escaneo integral por streaming con cuarentena, conteos y recibos exactos) o si aparecen formatos que requieren ajustar el contrato. Nunca completar precios con supuestos.
3. A3: contrastar timestamps locales de EURUSD con referencias C03 en 2016–24 y evidencia de zona/semántica (invierno/verano, DST); no asumir offset fijo. A4: cobertura, gaps, duplicados, sincronización BID/ASK y siete pares; certificar Parquet segregado por par/lado/año tras verificar paridad y trazabilidad. Los nombres A2-A4 son planificación técnica, no pasos completados. Mantener originales y reserva.

## Hoja de ruta R17 (propuesta científica; ejecutar por gates)
R17.0 preparación y auditoría; R17.1 caracterización de los siete pares por cinco fases; R17.2 dependencias temporales; R17.3 factores monetarios excluyendo par objetivo; R17.4 ablación individual; R17.5 capacidad conjunta/sincronización; R17.6 regímenes; R17.7 ML; R17.8 DL sólo si hay justificación; R17.9 profundidad histórica; R17.10 generalización; R17.11 cierre. Comparar control EURUSD y candidatos en misma muestra, datos causales, 2006–19 como desarrollo inicial, 2020–24 retrospectivo walk-forward ya reutilizado, 2025–26 restringido; criterios, hipótesis y multiplicidad antes de cada ejecución. GEOM_R50 congelado; R16.14-B1/B sigue independiente y bloqueado por requisitos propios. No incorporar otros mercados automáticamente. El proyecto svm-forex-quant S00–S06 es distinto y no cambia permisos o gates con R17.
