# R19.0 — Dictamen de revisión del informe original

Fecha Colombia: 2026-12-29. Se recibe `informe_R19_0.json`, generado en WSL en `/mnt/c/Estrategia SVM Quant/Datos/R19_0_resultados_20261229_200338`. El informe adjunto tiene SHA-256 `60c2b7bafec504787c94470770d96473be84bce22f93fb4dc992b14066923242`.

## Cotejo de evidencia

- Repositorio y rama comprobados: `c8a78e6913972cd35944037dc145800e2d463b43` antes de este dictamen. Se comprobó SHA-256 de los contenidos UTF-8 del prerregistro y del código auditador leídos de GitHub: `01996b7a7437837d9fcaf5eb0cf82ec0e98b539af1354554158f29dcc0ba65b6` y `131c3dffb087ab7127fbfb1cf7f359200dfc9beb213adb634bfe31ee512c3873`, respectivamente; coinciden con el JSON.
- Estado del informe: AUDIT_PASS_PROVISIONAL; REVIEW_BEFORE_R19_1_NO_TRAINING_AUTHORIZATION. 19 años 2006–2024; 7.115.877 minutos de unión; 7.076.423 con BID completo simultáneo en los siete pares. Sin entrenamiento, pronósticos ni acceso declarado a reserva 2025–2026.
- Cotejo de consistencia del JSON: suma de minutos, BID y barras completas de siete; agenda anual y por fase; sumas de ready, observed y windows60 por par; paridades R17 y PRE1; gates PRE1/PRE2; 56 comprobaciones de prefijo PRE1 y 7 PRE2, todas PASS. PRE2 con perturbación futura por par y paridad de X/ATR/ready de EURUSD. Esto acredita controles reportados de entradas, no de pronósticos aún inexistentes.
- AUDUSD: 4.629 cruces ASK<BID de apertura y 3.436 de cierre, reconciliados con A4P solo de modo diagnóstico. ASK no predictor. B0 congelado declarado SHA-256 `e5acbbef31f808195917ece03fc96f22ef1087df5a9ea7e92cd2cca1035ec4c2`, 11.740 emisiones OOF existentes, 6.449 archivadas exteriores, 25 adicionales etiquetadas, 51 sin etiqueta.
- Los hashes de las matrices y agenda se registran abajo para revalidación física en Ubuntu. No se han recibido los NPZ, CSV de agenda ni particiones; no se afirma haberlos rehasheado independientemente. Revalidación obligatoria de identidad, esquemas, cortes, unidades, máscaras y paridad antes de R19.1. Tampoco se ha certificado externamente el reloj EET civil, sello M1 o latencia.

## Diagnóstico de faltantes

Periodo exterior 2020–2024 (reutilizado, no confirmatorio), denominador 6.525 aperturas por par. Todos elegibles PRE1/PRE2 antes del corte, 100% por año y fase, por encima de los límites 90% anual/80% fase. Resultados posteriores:

| Par | Etiquetas | Sin etiqueta | Etiquetas % | Casos elegibles y etiquetados hasta 2015 (antes de embargo) |
|---|---:|---:|---:|---:|
| EURUSD | 6474 | 51 | 99,22 | 12600 |
| GBPUSD | 6496 | 29 | 99,56 | 12531 |
| USDJPY | 4385 | 2140 | 67,20 | 4999 |
| USDCAD | 6496 | 29 | 99,56 | 12430 |
| AUDUSD | 6496 | 29 | 99,56 | 12570 |
| NZDUSD | 6496 | 29 | 99,56 | 12600 |
| USDCHF | 6482 | 43 | 99,34 | 12523 |

Etiquetas de los siete simultáneos: 4359 (66,80%), faltan 2166 (33,20%). USDJPY está sin etiqueta en 2140 de esas 2166 aperturas (98,80%); no implica que todos los demás estén completos allí. En 2020–2024 la unión cuenta 1.872.297 minutos y 4.026 carecen de BID USDJPY (0,21503%). Al exigir cada minuto de la fase para observar el rango, una falta basta para dejar la etiqueta desconocida. El detalle agregado no identifica si cada ausencia procede de la fuente, de la decodificación, de exclusiones previas o de la sincronización. No afirmar esa causa de origen. No rellenar OHLC ni convertir faltantes en fracasos.

| Año | Aperturas | USDJPY etiquetado | Los siete etiquetados |
|---|---:|---:|---:|
| 2020 | 1310 | 957 | 956 |
| 2021 | 1305 | 898 | 898 |
| 2022 | 1300 | 951 | 927 |
| 2023 | 1300 | 808 | 807 |
| 2024 | 1310 | 771 | 771 |

| Fase | Aperturas | USDJPY etiquetado | Los siete etiquetados |
|---|---:|---:|---:|
| TK | 1305 | 664 | 662 |
| TK+LD | 1305 | 1123 | 1121 |
| LD | 1305 | 957 | 954 |
| LD+NY | 1305 | 941 | 931 |
| NY | 1305 | 700 | 691 |

USDJPY: 13.688/24.785 etiquetas globales; 4.999 elegibles y etiquetadas acumuladas hasta 2015 antes de embargo, muy por encima del mínimo de 100 que debe verificarse exactamente por corte. 2016–2019 observadas 969, 977, 985, 972 (elegibles todas ellas), y 2016 tiene más de 100 por fase (155, 240, 206, 202, 166 en orden TK/TK+LD/LD/LD+NY/NY). Estos conteos son un indicio de viabilidad de arranque, no certificación de la distribución calibrada ni garantía de frecuencia/estabilidad de eventos. El bloque previo 2014–2016 tiene 414,679,586,561,408 aperturas elegibles y etiquetadas simultáneas por fase antes de aplicar los embargos específicos del control FIJO. El menor observado por año/fase no autoriza cambiar el universo.

## Custodia de salidas WSL

| Archivo | SHA-256 declarado en el informe |
|---|---|
| PRE_EURUSD.npz | f5365b56286244286db36a6afe8b34a27c3850533bf8d9a45bd34ad35cb5aec6 |
| PRE_GBPUSD.npz | 52e822b19ddcc23464436339d3c58e1048ff10d80a266e6ebdc50fdccce3bd34 |
| PRE_USDJPY.npz | 1f41cdab42d6079490f5d52df2721b4d0ffd3d81ffdb437a276ef3475216d26d |
| PRE_USDCAD.npz | 981d10b8a5aa2feddd58acc1e85626d099d0cec55f8cbca4adc8cb51211e1cf4 |
| PRE_AUDUSD.npz | 6246cc451db510b0eb1b62651f72bd7bded2a14469dbb09efba229084fddd11d |
| PRE_NZDUSD.npz | 46aedef80adfbc939ee8bba41c30ca935abb5465fdff6ee67ec8f1c007be4f4e |
| PRE_USDCHF.npz | 499b1640c6d1d40f3087aff4549737f52fd320cc7047d10d747166f8867f1660 |
| agenda_R19_0.csv.gz | 58dc51db51746f8a60583c3946c8869d93a36d50079cd4f81b207f47d864a97a |

## Dictamen

**R19.0: revisión documental satisfactoria, AUDIT_PASS_PROVISIONAL, apto para proponer preparación de R19.1 sin autorización de entrenamiento aún.** Mantener los siete pares y la regla de observabilidad original. R19.1 tiene muestras candidatas suficientes para preparar seis réplicas locales fijas, OOF 2016–2019 únicamente en esta etapa, 4 cortes anuales × 6 pares × 5 cuantiles = máximo 120 ajustes. EURUSD B0 congelado, sin ajustes nuevos. Objetivos 10/20/30/40 se derivarán de una distribución histórica causal en R19.2; 40 primario. En R19.3 potencia y cotas para H1–H4; si resultan no identificables o insuficientes no promover selector. No descartar datos ex post ni tratar ausencias como aciertos/fallos: mantener cotas prerregistradas para contrastes y Brier y bootstrap de bloques conjuntos, incluidos ceros por elección coincidente. La cobertura posterior podría impedir conclusión favorable, aun con suficientes ejemplos para entrenar. Sin cambiar hipótesis, criterios, modelos o datos. No acceder a 2025–26, no entrenar sobre 2020–24 en R19.1, sin dirección/backtesting. Solicitar autorización separada para preparación y entrenamiento experimental.
