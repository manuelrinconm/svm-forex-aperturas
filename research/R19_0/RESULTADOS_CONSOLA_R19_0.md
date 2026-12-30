# R19.0 — Recibo de auditoría real y revisión de viabilidad

Fecha de ejecución, Colombia: 2026-12-29. Evidencia: salida completa de consola WSL aportada por Manuel; el JSON original y las huellas de los artefactos de salida aún no se han recibido. Este recibo no sustituye su cotejo.

- Base de código auditada: `872b4ea897324ec35fe45701a3028d7e27c435d7`.
- Paquete SHA-256 `4383ecdebaac912b5facf782a457122673ed8bd35179bb300b8cfd915d617979`: OK; todos los archivos listados en el manifiesto OK.
- Ocho pruebas R19.0, cinco pruebas preapertura y verificación interna heredada: OK.
- 19 particiones anuales reales autenticadas, 2006–2024; 24.785 aperturas y 173.495 filas par-fase.
- EURUSD R17: 24.262 filas, 2.959.964/2.959.964 celdas iguales. PRE1: 24.785 filas, 3.023.770/3.023.770 celdas iguales. PRE2: 24.785 filas, 3.023.770 celdas reportadas, sin fallo declarado.
- 8 comprobaciones PRE1 de prefijo por par (56 PASS en la consola), incluidas fronteras de año, DST divergente y hueco intradía.
- `AUDIT_PASS_PROVISIONAL`, `REVIEW_BEFORE_R19_1_NO_TRAINING_AUTHORIZATION`.
- `training=false`, `holdout_accessed=false`, 1824,4097 s.
- Informe en WSL: `/mnt/c/Estrategia SVM Quant/Datos/R19_0_resultados_20261229_200338/informe_R19_0.json`.

## Disponibilidad global 2006–2024

Denominador: 24.785 aperturas por par. Ready PRE1 y PRE2 coinciden en conteos; observed indica etiqueta completa, no acierto predictivo.

| Par | Ready PRE1 | Ready PRE2 | Observed | Observed % | Ventana 60 completa |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 24375 | 24375 | 24672 | 99.54% | 24700 |
| GBPUSD | 24371 | 24371 | 24625 | 99.35% | 24683 |
| USDJPY | 21768 | 21768 | 13688 | 55.23% | 19734 |
| USDCAD | 24372 | 24372 | 24524 | 98.95% | 24643 |
| AUDUSD | 24375 | 24375 | 24664 | 99.51% | 24702 |
| NZDUSD | 24375 | 24375 | 24694 | 99.63% | 24706 |
| USDCHF | 24372 | 24372 | 24497 | 98.84% | 24641 |

## Cohorte exterior 2020–2024

- 6.525/6.525 aperturas con los siete pares técnicamente elegibles, tanto globalmente como en cada año (1310, 1305, 1300, 1300, 1310) y cada fase (1305 por fase). Gates de cobertura técnica: PASS.
- Solo 4.359/6.525 (66,80%) cuentan con elegibilidad y etiqueta observada simultánea de los siete pares; 2.166 (33,20%) no tienen al menos una etiqueta completa. Diferenciar elegibilidad antes del corte de observabilidad posterior.
- USDJPY merece especial revisión por sus 13.688 etiquetas completas de 24.785 en todo el periodo. La consola no desagrega su contribución a la falta de etiquetas exteriores por año/fase; no se atribuye automáticamente todo el déficit a ese par.

## Dictamen provisional

Apto en los controles técnicos reportados; no constituye una prueba de capacidad predictiva, calibración o eficacia del selector. No eliminar USDJPY ni reducir el universo tras observar resultados. No imputar etiquetas faltantes como cero ni seleccionar aperturas completas ex post para el contraste principal. Mantener el tratamiento prerregistrado de contrastes pareados, casos de elección coincidente y cotas de diferencia para resultados desconocidos, con bootstrap temporal y decisión inconclusa si procede. Revisar primero la cobertura y causas de ausencia por año, fase y par en el JSON. Reloj EET civil y semántica M1/latencia siguen provisionales. 2020–2024 es exploratorio retrospectivo, no confirmación independiente.

Siguiente: recibir y cotejar informe_R19_0.json original, revisar las condiciones de viabilidad y autenticar sus artefactos antes de solicitar autorización explícita y separada para R19.1 (réplicas locales). C122 R17 y B0 PRE congelados. Sin nuevas predicciones, entrenamiento, acceso a 2025–2026, backtesting ni dirección. No se alteran los criterios del prerregistro.
