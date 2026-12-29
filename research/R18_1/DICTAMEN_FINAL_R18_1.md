# R18.1 — Cierre definitivo del contraste histórico
28-12-2026 Colombia. Informe agregado original de WSL recibido (SHA256 473b247c4fb709affd9071fbd4fd06cd8be4e4975dd805328764a644137b1984; 1.128.488 bytes). Se cotejó el recibo con la consola y las huellas de preparación/código. No se han recibido ni recalculado las predicciones por fila; su autenticación y paridad de métricas se verificará en Ubuntu con --verify de R18.2. No modificar el original. C122 congelado.

| Rama | Pinball | MAE P50 | RMSE P50 | Cob.80 % | Ancho80 | IS80 | Cob.50 % | Ancho50 | IS50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|B0|3.486450|9.5883|16.0913|81.563|29.9716|47.5247|53.062|14.9318|31.5424|
|B1|3.485473|9.5859|16.0993|81.734|30.1356|47.4576|52.551|14.9544|31.5546|
|M|3.488645|9.5834|16.0865|81.687|30.0892|47.5634|52.783|14.9198|31.5808|
|C11|3.566227|9.7646|16.2391|82.990|33.6040|48.6664|53.931|16.2749|32.3288|
|PLACEBO|3.489616|9.5784|16.0714|81.827|30.2752|47.6644|53.031|15.0100|31.5697|
|B0_PRE2|3.486450|9.5883|16.0913|81.563|29.9716|47.5247|53.062|14.9318|31.5424|
|CALENDAR|5.284803|14.1748|19.3148|78.570|60.9806|73.8926|49.419|29.5950|47.7895|
|ATR_MOVIL|3.678557|10.0427|16.5135|79.315|31.7082|50.6198|49.636|15.1803|33.2379|
|R17|3.486826|9.5620|16.0323|81.749|30.1569|47.6136|52.551|14.7966|31.5672|

Reducción B1 vs B0 +0,028027% (IC98,333 [−0,171852%; +0,228050%]); no promover. Comparación descriptiva: B1 ajusta con soporte más pequeño, no ablación estricta de una sola variable. M vs B1 −0,091009% (IC98,333 [−0,227625%; +0,046506%]); CLOSE_BELOW_PRACTICAL. M vs B0 −0,062956%; M vs placebo en soporte compartido +0,025634%, IC98,333 [−0,140779%; +0,200597%], sin evidencia de transmisión rápida. B0 vs R17 +0,010777% (IC98,333 [−0,375047%; +0,381069%]); no demuestra equivalencia formal. B0 y PRE2 tienen agregados exactamente iguales, paridad por fila pendiente. B0 vs ATR móvil +5,222344% y C11 +2,237034% en pinball descriptivo; evitar promover B1 por diferencia mínima. 5/13 puertas M aprobadas, no adopción.

## Calibración y detección de R (no direccional)
| Rama | R≤P10 | R≤P25 | R≤P50 | R≤P75 | R≤P90 | Precisión P50≥40 | Sensibilidad P50≥40 |
|---|---:|---:|---:|---:|---:|---:|---:|
|B0|7.99%|21.41%|47.95%|74.48%|89.55%|74.57%|43.23%|
|B1|7.85%|21.60%|47.71%|74.15%|89.58%|73.41%|43.10%|
|M|7.95%|21.54%|48.04%|74.32%|89.64%|73.89%|43.23%|
|C11|8.33%|23.15%|49.53%|77.08%|91.32%|69.85%|45.43%|
|PLACEBO|7.78%|21.57%|47.91%|74.60%|89.61%|73.37%|43.56%|
|B0_PRE2|7.99%|21.41%|47.95%|74.48%|89.55%|74.57%|43.23%|
|CALENDAR|19.21%|42.30%|72.07%|91.43%|97.50%|52.74%|48.23%|
|ATR_MOVIL|10.09%|25.12%|49.73%|74.76%|89.41%|65.93%|49.70%|
|R17|7.83%|21.63%|47.90%|74.18%|89.58%|73.90%|42.70%|

| Fase B0 | n | MAE | Cob.80 | R<P10 | R>P90 | IS80 |
|---|---:|---:|---:|---:|---:|---:|
|LD|1289|8.2006|84.41%|8.53%|7.06%|38.5230|
|LD+NY|1282|15.5853|78.08%|6.40%|15.52%|75.7600|
|NY|1290|8.7196|81.47%|11.40%|7.13%|46.6765|
|TK|1293|8.2977|82.37%|5.80%|11.83%|40.4115|
|TK+LD|1295|7.1870|81.47%|7.80%|10.73%|36.4798|

LD+NY representa 32.0% de pérdida pinball B0. B0 P50≥40: 869 avisos, 648 aciertos de 1499 eventos, 74,57% precisión, 43,23% sensibilidad. Rango total, no alcance limpio. Comparaciones de alertas a tasa distinta no inferenciales. P90 y regímenes por año/fase disponibles en informe original, diagnósticos sin selección.

## Custodia y causalidad
54/54 PASS de prefijos (seis ramas × nueve cortes), 270 ajustes, 481,21 s pared, 826,31 s CPU, 366928 KiB RSS; sin holdout según recibo. 6449 archivo, 6447 común, 25 adicionales. Coincide salida previa de potencia 2017–19, MDE80 0,38836%. No certifica reloj físico ni causalidad universal. Los 2020–24 son desarrollo reutilizado.

Huellas informadas por WSL:
- prepared_sha256: f4d13bf5a935e3f2cbe87b78dbb119e144e6377489ee003b593c83488143c6b8
- predictions_sha256: e5acbbef31f808195917ece03fc96f22ef1087df5a9ea7e92cd2cca1035ec4c2
- loss_sha256: 876f2b81f0ee2b61074fc81d612063787b0a6742462d9eafeba1c0ec28d281d2
- ledger_sha256: 991de9196ab569a9db142648e38d302a26dce765152b2ae76cf68a2a1c68eb70
- script_sha256: 89982273ad05ed882acfdeacd5802e60501d79b014d45e98d288cb588896973e

Cierre: no incorporar z propio ni F (no se demuestra mejora relevante); B0 como base PRE fija para R18.2 y R18.3, según Astra p.13, no encadenar ganadores. C122 original permanece intacto. R18.2 se prepara sin ejecutar experimento real; autorización independiente obligatoria. 2025–26 reservados.
