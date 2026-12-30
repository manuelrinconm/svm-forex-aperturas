# R19.1 — Verificación real previa al entrenamiento

Fecha Colombia 2026-12-29. Fuente: transcripción de Ubuntu aportada por Manuel, SHA-256 del archivo adjunto `55159a13456859a92ac5dbfce15175355a4c3fdc7efb75f8764225f9dae49d38`. El JSON impreso es completo; no se ha recibido directamente el archivo JSON local. Ruta declarada: `/mnt/c/Estrategia SVM Quant/Datos/R19_1_PREP_20261229_205854/informe_PREP_R19_1.json`.

- Paquete y manifiesto OK; 11 pruebas sintéticas OK (5,312 s). No confundir sus ajustes artificiales con ajustes reales.
- **INPUTS_VERIFIED_NO_TRAINING**, fits=0, training=false, holdout_accessed=false. sklearn=1.8.0. Hash del script coincide con versión congelada: `74c07a5d760f8e22df954a3ea6e093cfeaac5ae0b9dbce0a65f3357bb8d4a62d`. Informe R19.0 y prerregistro coincidentes con huellas congeladas.
- Según ejecución real, pasaron autenticación de siete matrices y agenda de R19.0, ancla PRE1 y B0, esquemas, embargo, causalidad de entradas y conteos. No se han generado nuevos pronósticos.

| Par | Entrenamiento 2016 | 2017 | 2018 | 2019 | Emisiones elegibles internas | Desenlaces observados |
|---|---:|---:|---:|---:|---:|---:|
| EURUSD |12595|13895|15191|16487|5215|5188|
| GBPUSD |12526|13826|15122|16418|5215|5188|
| USDJPY |4995|5964|6941|7927|5215|3903|
| USDCAD |12425|13725|15021|16317|5215|5188|
| AUDUSD |12565|13865|15161|16457|5215|5188|
| NZDUSD |12595|13895|15191|16487|5215|5188|
| USDCHF |12519|13806|15078|16345|5215|5082|

Cada par y corte supera mínimo de 100 ejemplos. 5215 aperturas 2016–2019 por par (1305,1300,1305,1305 por año), PRE1 y PRE2 elegibilidad 100%. Total 36505 par-fase elegibles, 34925 observadas (95,67%), 1580 faltantes. USDJPY: 3903/5215=74,84%, 1312 desconocidas. Cobertura de etiquetas no equivale a aciertos ni a disponibilidad simultánea de los siete resultados. Criterios de faltantes sin modificación; no imputar o excluir este par. Para EURUSD, los conteos de entrenamiento son diagnósticos, no autorizan refit; se copia B0.

Dictamen: preflight real aprobado según recibo. Puede solicitarse autorización separada para 120 ajustes locales (6×4×5) y emisiones OOF 2016–2019 únicamente. Sin autorización de entrenamiento todavía, no evaluar 2020–2024, sin acceso 2025–2026, dirección o backtesting. La sensibilidad PRE2 de los seis pares usa los mismos modelos; EURUSD PRE2 de B0 fijo sigue sin pesos verificados. Reloj provisional. No modificar el protocolo ni interpretar estos controles como capacidad predictiva.
