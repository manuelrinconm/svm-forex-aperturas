# R10.5 — Distribución bilateral: resultados de referencia
19 diciembre 2026. Protocolo previo commit 3139fd27bb60ffb50f47ef24bc7e21a211ca8359. 6449 fases, 2020–24, mismos folds. Réplica Ubuntu completada (adenda). No se evaluaron etiquetas 2025–26.

| Modelo | Pinball bilateral | U | D | MAE P50 | Cobertura 80 | Ancho 80 | IS80 |
|---|---:|---:|---:|---:|---:|---:|---:|
| CAL | 3.7686 | 3.7411 | 3.7962 | 10.4834 | .7958 | 32.5797 | 50.4160 |
| ATR_FIJO | 3.5505 | 3.5298 | 3.5712 | 10.0329 | .7982 | 31.8283 | 46.5016 |
| ATR_MOVIL | 3.5584 | 3.5397 | 3.5770 | 10.0611 | .7921 | 31.6602 | 46.5432 |
| HGB_C11 | 3.5499 | 3.5200 | 3.5799 | 10.0637 | .7868 | 30.2727 | 46.3219 |
| HGB_C122 | 3.5485 | 3.5229 | 3.5740 | 10.0402 | .7723 | 28.9020 | 46.4761 |
| SIM_ATR | 3.5538 | 3.5326 | 3.5750 | 10.0480 | .7958 | 31.8870 | 46.5017 |
| SIM_R50 | 3.5203 | 3.5032 | 3.5375 | 10.0014 | .7969 | 30.8191 | 45.8160 |

Gates HGB_C11, HGB_C122 y SIM_ATR FAIL; SIM_R50 PASS. Delta pinball SIM_R50 vs ATR_MOVIL -.0380 [-.0516,-.0240], U -.0365 [-.0543,-.0182], D -.0395 [-.0624,-.0152]. Vs SIM_ATR -.0334 [-.0406,-.0260]. Contraste secundario post hoc vs ATR_FIJO -.0302 [-.0450,-.0144] (mismos bloques). Mejora relativa vs ATR_MOVIL ~1.07%; pequeña. Cobertura 80 marginal promedio 79.69%, no cobertura conjunta. Cobertura 50 .4971. Mejora sobre ATR_MOVIL en cada año, sobre ATR_FIJO en 4 de 5 (2020 excepción). Sin evidencia de dirección. R de escenarios SIM_R50 pinball 3.5208 vs D1 raw 3.5382, cobertura 80 .8164 vs .7820, mismo MAE mediana 9.6626; diagnóstico descriptivo, no reemplazar candidato D2 sin prueba. Paridad de cuantiles R de ATR_MOVIL con D1 PASS. No sumar cuantiles marginales. No afirmar predicción de secuencia ni del adverso antes de objetivo.

Candidato de desarrollo SIM_R50: simetría, magnitud pronosticada D1 P50, forma de distribución histórica de pares normalizados por ATR; siguientes pasos calibración/diagnóstico de intervalos marginales y eventos conjuntos, luego adversidad temporal. No validación prospectiva; 2020–24 reutilizado, 2025–26 ya conocido por R08. 

Script predecir_distribucion_bilateral.py SHA256 160d87e7fab2315fd572728d454f37fc5d49edc5ec3737ba9635c55186f76377; requiere R09.1, R10.1, R09-D1, CPU numpy/pandas/sklearn. Resultados resultados_R10_5. No modificar V3.1.

## Réplica Ubuntu
6449 fases; mismos gates, SIM_R50 PASS. Pinball 3.5201 (U 3.5011, D 3.5391), MAE 9.9989, cobertura marginal 80 .7962, ancho 30.8709, IS80 45.8246; delta vs ATR_MOVIL -.0382 [-.0516,-.0248], U -.0385 [-.0568,-.0198], D -.0379 [-.0613,-.0121]. R de escenarios pinball 3.5219, cobertura .8135. Diferencias pequeñas por entorno y D1, no réplica bit a bit; conclusión confirmada. 2025–26 no evaluados según log.
