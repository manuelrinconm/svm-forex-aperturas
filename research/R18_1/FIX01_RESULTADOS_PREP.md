# R18.1 — FIX01 y recibo de preparación
28-12-2026, Colombia. Autorización explícita posterior a la preparación: documentar/corregir FIX01, probar regresión, congelar y ejecutar R18.1 conforme al protocolo, publicar resultados agregados. Esta autorización reemplaza exclusivamente el bloqueo temporal de ajuste descrito en PROTOCOLO_R18_1.md. El protocolo científico permanece byte a byte intacto (padre 4bfc4453a2933d226c3169c9852a8c18388762f2).

## Incidencia y reparación
La primera preparación se detuvo por desacuerdo de disponibilidad EURUSD con R18.0. El diagnóstico local de Manuel mostró tres aperturas TK de 1 de enero a 00:00 UTC (2007, 2008, 2010), en los seis pares. Para PRE1 el corte es 23:59 del 31/12 anterior; la ventana de marcas M1 es [22:59,23:59), de longitud 60. Retener las últimas 60 filas incluyendo 23:59 omitía 22:59. FIX01 conserva las últimas 61 filas del año previo, sin cambiar la ventana de cálculo ni admitir información posterior al corte. Una sola línea de producción cambia de -60 a -61 en ambos arrays. Original SHA256 9df79f95f6a25482e7d9a7f2c4b15493d8d984060a3c618de7758167a646070c; FIX01 SHA256 89982273ad05ed882acfdeacd5802e60501d79b014d45e98d288cb588896973e.

| Par | Ventanas completas antes | Después |
|---|---:|---:|
| EURUSD | 24697 | 24700 |
| GBPUSD | 24680 | 24683 |
| USDJPY | 19731 | 19734 |
| USDCAD | 24640 | 24643 |
| AUDUSD | 24699 | 24702 |
| NZDUSD | 24703 | 24706 |
| Total | 143150 | 143168 |

18 diferencias reparadas; paridad exacta con la disponibilidad R18.0 en 24.785 × 6 posiciones. La regresión artificial nueva prueba continuidad de 61 marcas, un OHLC realmente ausente de USDJPY y un hueco temporal real; verifica la volatilidad únicamente con precios (sin volumen negociado), prefijos y paridad con el cálculo global R18.0. Contra la versión original falla (11/18 posiciones discrepantes en el ensayo); con FIX01 pasan las 13 pruebas, incluidos los ajustes **sintéticos** de interfaz. Ver AUTOPRUEBAS_sinteticas.txt. No se han cambiado variables, hiperparámetros, objetivo ni criterios de aceptación.

## Recibo real WSL
Evidencia: salida de consola de Manuel de la preparación corregida local, no reproducción independiente de precios en este entorno. La preparación se completó con PREPARED_NO_TRAINING, 19 particiones 2006–2024, 24.785 fases programadas, 9 comprobaciones reales de prefijo PRE1/PRE2 y factor, 6.449 claves archivadas, PRE2 elegible en ellas; sin entrenamiento ni acceso reservado. Son huellas fijas del recibo, no resultados predictivos:
- R18_1_PRE.npz: f4d13bf5a935e3f2cbe87b78dbb119e144e6377489ee003b593c83488143c6b8
- agenda_PRE.csv.gz: 4b4214c51791f5fb5ec034a9975c0ac83d16ce28a9cb2baf55ab15193c6253f9
- r18_1.py: 89982273ad05ed882acfdeacd5802e60501d79b014d45e98d288cb588896973e
- Directorio local: R18_1_PREP_FIX01_* dentro de /mnt/c/Estrategia SVM Quant/Datos. El lanzador identifica exclusivamente el recibo coincidente y comprueba sus archivos.

Cobertura de F en elegibles 2020–24: 6500/6525 = 99,62%; soporte conjunto z propio y F: 6494/6525 = 99,52%. Por año F: 2020 1302/1310, 2021 1300/1305, 2022 1300/1300, 2023 1296/1300, 2024 1302/1310. Es disponibilidad técnica previa a conocer etiqueta, no exactitud. El lanzador confirma las coberturas por año y fase contra el NPZ autenticado, incluyendo elegibles sin etiqueta.

## Orden autorizado de ejecución
Usar únicamente el preparado autenticado; no reescanear panel, entrenar ni sustituir el C122 congelado. --execute reconstruye/contrasta el factor y verifica agenda, integridad y muestras de prefijo, después genera OOF 2016–19 (2016 arranque), registra potencia de 2017–19 antes de cualquier ajuste externo, luego OOF 2020–24. Una potencia insuficiente no modifica el protocolo: clasificación exploratoria sin promoción conforme a las reglas congeladas. Un fallo obligatorio de integridad/causalidad detiene. Finalmente se guardan el informe agregado, pérdidas y predicciones locales. Los pronósticos reales, potencia, causalidad de modelos, calibración y dictamen todavía están pendientes de ejecución WSL. Enviar únicamente informe_R18_1.json, potencia_PRE_EXTERNA.json o consola; no series de precios ni NPZ. No explorar 2025–26, dirección ni backtesting. Reloj EET civil, semántica M1 y latencia siguen provisionales; 2020–24 no es confirmación independiente.
