# R17.0 — Inventario y preflight de CSV Dukascopy

Fecha: 2026-12-21. Evidencia: salidas de terminal WSL aportadas por Manuel; no acceso directo a CSV desde ChatGPT. Estado: auditoría preliminar, NO CERTIFICADO para entrenamiento.

## Localización y reproducción
- Windows: C:\Users\manue\OneDrive\Documentos\Datos\Pares de divisas
- WSL2 Ubuntu: `/mnt/c/Users/manue/OneDrive/Documentos/Datos/Pares de divisas` (usar comillas).
- 14 CSV, 6.0 GiB, JForex/Dukascopy, siete pares BID y ASK M1. Patrón exacto: `<PAR>_1 Min_<Ask|Bid>_2006.01.01_2026.12.21.csv`.
- Manifiesto local generado: `$HOME/auditoria_forex/R17_0/SHA256SUMS.txt` (14 líneas). Informe: `$HOME/auditoria_forex/R17_0/estructura_csv.txt`. Los hashes iniciales son huellas locales, no autenticación del proveedor. Revalidar con `sha256sum -c "$HOME/auditoria_forex/R17_0/SHA256SUMS.txt"` desde carpeta original. Dos errores de sincronización OneDrive observados inicialmente (USDCHF Ask, USDJPY Bid); lectura completa reportada, respaldo nube no verificado.
- Primer registro mostrado en todos: 2006.01.02 00:00:00 EET. Últimos registros 2026.12.21 entre 19:59 (EURUSD Ask) y 20:55 (USDJPY Bid), EET. Cobertura continua no demostrada.

## Conteos de filas y campos separados por coma (awk, excluye encabezado)

| Archivo | Filas | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|---:|
| AUDUSD Ask | 7852085 | 0 | 0 | 0 | 46 | 414616 | 7437423 |
| AUDUSD Bid | 7852089 | 0 | 1 | 2 | 40 | 414810 | 7437236 |
| EURUSD Ask | 7852075 | 0 | 0 | 1 | 31 | 334420 | 7517623 |
| EURUSD Bid | 7852078 | 0 | 0 | 0 | 11 | 349340 | 7502727 |
| GBPUSD Ask | 7852093 | 13 | 57 | 77 | 319 | 435437 | 7416190 |
| GBPUSD Bid | 7852098 | 2 | 19 | 38 | 211 | 440151 | 7411677 |
| NZDUSD Ask | 7852102 | 0 | 0 | 0 | 0 | 697835 | 7154267 |
| NZDUSD Bid | 7852106 | 0 | 0 | 0 | 0 | 702771 | 7149335 |
| USDCAD Ask | 7852112 | 16 | 98 | 109 | 658 | 584956 | 7266275 |
| USDCAD Bid | 7852115 | 12 | 47 | 121 | 606 | 586818 | 7264511 |
| USDCHF Ask | 7852119 | 13 | 29 | 75 | 521 | 586610 | 7264871 |
| USDCHF Bid | 7852125 | 10 | 34 | 62 | 491 | 584263 | 7267265 |
| USDJPY Ask | 7852128 | 123 | 452 | 1765 | 11001 | 436981 | 7401806 |
| USDJPY Bid | 7852131 | 95 | 427 | 1492 | 9975 | 436099 | 7404043 |
| Total | 109929456 | 284 | 1164 | 3742 | 23910 | 7005107 | 102895249 |

## Hallazgos y bloqueo
Encabezado literal: `Time (EET),Open,High,Low,Close,Volume`. Coma decimal y delimitador coinciden, sin comillas en ejemplos. Ejemplo EURUSD Bid: `2006.01.02 00:00:00,1,18436,1,1845,1,18436,1,18437,528,1`. Volumen y precios pueden ser enteros; filas de 6–11 campos. No asumir que 10 campos implica volumen entero ni que reconstrucción es unívoca. No reemplazar comas globalmente. Recomendación: exportar muestra corta con punto decimal y coma delimitadora, o coma decimal y punto y coma delimitador, UTC explícito; verificar seis campos y paridad con fuente antes de reexportar todo. No borrar originales. EET no implica UTC ni offset fijo confirmado; verificar DST y convención de timestamps de apertura/cierre con proveedor y muestras de invierno/verano. No inferir cobertura por conteos. 

## Próximos pasos
1. Probar exportación pequeña inequívoca (EURUSD BID/ASK), confirmar UTC y precisión; decidir reexportación completa preferente frente a reconstrucción ambigua. Conservar manifiestos separados.
2. Auditar lectura, tipos, fechas, orden, duplicados, OHLC finitos positivos, volumen, gaps y calendario; comprobar BID/ASK por timestamp, cobertura común y velas cerradas. No rellenar huecos ni inferir orden intraminuto. Reportar anomalías antes de corregir.
3. Normalizar a Parquet por par/lado/año con recibos y hashes; no subir CSV crudos ni pesos a GitHub. Comparar EURUSD con histórico certificado C03 antes de cualquier sustitución; mantener GEOM_R50 congelado.
4. R17 investigación multivariada propuesta; adquisición de siete pares realizada por Manuel. Auditoría técnica autorizada, no entrenamiento ni cambio de protocolo. 2025–26 reservados: sólo integridad técnica, sin análisis predictivo ni calentamiento. Ticks descartados. Otros instrumentos intermercado sólo propuesta. R16.14-B1/B sigue pendiente por gates propios.
