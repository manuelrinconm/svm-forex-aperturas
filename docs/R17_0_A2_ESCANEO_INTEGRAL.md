# R17.0-A1 — Resultado del piloto y protocolo R17.0-A2

Fecha: 2026-12-21 (Colombia). Evidencia A1: terminal WSL enviada por Manuel. El código A1 SHA256 a3bc80f874a30a9bf722140a46eed487e24227c4a4a618480bf0c31660db518b fue verificado; pruebas 10/10 PASS; 14/14 archivos inspeccionados tras SHA256 exacto. Informe local: `/home/manuel/auditoria_forex/R17_0/piloto_A1_20261221_174443.json`. No se recibió el JSON detallado ni se leyeron los 14 nuevos CSV directamente en ChatGPT.

## Resultados A1

| Par | ASK filas | ASK OHLC ambiguo | BID filas | BID OHLC ambiguo |
|---|---:|---:|---:|---:|
| AUDUSD | 50000 | 0 | 50000 | 0 |
| EURUSD | 50000 | 0 | 50000 | 0 |
| GBPUSD | 50000 | 0 | 50000 | 0 |
| NZDUSD | 50000 | 0 | 50000 | 0 |
| USDCAD | 50000 | 0 | 50000 | 0 |
| USDCHF | 50000 | 0 | 50000 | 0 |
| USDJPY | 50000 | 161 | 50000 | 189 |
| Total | 350000 | 161 | 350000 | 189 |

699650 OHLCV únicos (99.95%) y 350 OHLC ambiguos (0.05%); USDJPY 99.65% único. Todos los demás estados 0 en muestra. Gate de paso A1 PASS técnico acotado: identidad, clasificación completa y 14 archivos con 50k filas. Piloto no aleatorio, no extrapolar; no aprobar cobertura o autenticidad financiera. Decisión: conservar CSV íntegros; no inferir cotizaciones. UTC, calendario y disponibilidad siguen pendientes.

## R17.0-A2 — escaneo integral
Código [escaneo_csv.py](../research/R17_0_A2/escaneo_csv.py) commit 5ad8c3552f2f7ffe903e3f0378233aede7aaeef6, SHA256 d02f822e58173b95a654f8c0d4919ecb06477d861a7a4eb71172d98ac5fb5476. Importa el A1 exacto y verifica su hash. Antes de escanear exige el informe A1 local coherente con los totales, los resultados por archivo y los SHA reportados. Verifica manifiesto fijo y cuentas exactas de los [14 archivos preflight](R17_0_PREFLIGHT_DATOS_DUKASCOPY.md). Hash original completo calculado en la misma pasada, read-only; comprueba estabilidad de tamaño/mtime/inodo, filas, bytes, categorías y fechas. La ruta rápida para once campos se justifica porque sólo cabe una partición 2+2+2+2+2; compara números exactos sin float ni redondeo; para otro número de campos usa íntegramente la función A1. No cambia reglas de resolución. Cada fila no OHLCV única queda en índice de cuarentena por línea 1-based, offset de byte, longitud, hash de línea y estado; sin precios ni modificación de originales. El archivo original es fuente para recuperación. Se registran tasas por par/lado/año local, fechas y repeticiones globales de timestamp local (incluye posibles DST), adyacencias y huecos nominales, no cierres ni cobertura UTC; los timestamps válidos de filas ambiguas también participan en diagnóstico temporal. No se materializan precios.

Salida local nueva `$HOME/auditoria_forex/R17_0/escaneo_A2_<fecha>`: recibo JSON e índice TSV por archivo validado (sólo punteros), `informe_A2.json` agregado. Actualización cada millón de filas. Ante identidad/reconciliación incorrecta detiene lote, guarda estado parcial bloqueado y no publica índice de archivo fallido. Una interrupción puede dejar temporales; no reanuda automáticamente. Repetir en directorio nuevo, no editar crudos o subirlos. A2 PASS de ejecución si 14/14 y 109929456 filas reconciliadas; esto no implica que todas las filas sean utilizables. Revisar la distribución real de cuarentena y decidir A3/A4 según datos, sin adivinar precio/UTC.

## Evidencia local de implementación
10/10 pruebas PASS, Python 3.12.16; incluyen 20000 casos sintéticos de paridad rápida vs A1, decimales y enteros, ambigüedades, offset/hash de cuarentena, conteo de repeticiones locales no adyacentes, filas inválidas/fuera de intervalo, discrepancia hash/recuento, contrato A1. Regresión técnica: 100000 primeras filas del EURUSD 2019 anterior; 100000 clasificaciones idénticas a A1, todas OHLCV únicas. Ensayo de escaneo completo sintético 200000 filas únicas, PASS, 0.714 s en scratch; no estimación garantizada de tiempo WSL. No se ejecutó A2 sobre los 14 nuevos archivos locales. Sin nueva dependencia ni datos externos.

## Comando WSL
```bash
work="$HOME/auditoria_forex/R17_0"
repo="$HOME/proyectos/svm-forex-aperturas"
git -C "$repo" fetch origin research/caracterizacion-sesiones &&
git -C "$repo" show 5ad8c3552f2f7ffe903e3f0378233aede7aaeef6:research/R17_0_A2/escaneo_csv.py > "$work/escaneo_csv.py" &&
echo "d02f822e58173b95a654f8c0d4919ecb06477d861a7a4eb71172d98ac5fb5476  $work/escaneo_csv.py" | sha256sum -c - &&
python3 "$work/escaneo_csv.py" --self-test &&
python3 "$work/escaneo_csv.py" \
  --source "/mnt/c/Users/manue/OneDrive/Documentos/Datos/Pares de divisas" \
  --manifest "$work/SHA256SUMS.txt" \
  --pilot-report "$work/piloto_A1_20261221_174443.json" \
  --output-dir "$work/escaneo_A2_$(date +%Y%m%d_%H%M%S)"
```
Requiere A1 exacto previamente descargado en el mismo directorio; no cambia rama de trabajo. Enviar sólo resumen de terminal y/o JSON agregado; no subir CSV, índices de cuarentena ni precios. Si tarda varios minutos es normal.

Preservar GEOM_R50 y R16.14-B; 2025–26 únicamente integridad técnica; sin entrenamiento, pruebas predictivas, operación, adquisición o gasto. No se altera svm-forex-quant S00–S06. R17.0-A3/A4 pendientes de verificación de zona, semántica, cobertura y sincronización.
