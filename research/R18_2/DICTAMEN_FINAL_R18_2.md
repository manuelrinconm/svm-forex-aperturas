# R18.2 — Dictamen final: calibración especializada por fase

Fecha de registro: 2026-12-28 (Colombia). Estado: **CLOSE_BELOW_PRACTICAL**. No adoptar ni reoptimizar MIX. C122 R17 congelado; B0 PRE continúa como referencia independiente de R18.3.

## Evidencia y controles

- Informe agregado original: [Library](https://chatgpt.com/library?file_id=libfile_4fbc1e33cba88191b65ccdca69839f66&account_id=personal), SHA-256 `9573259c7e82de006d9bc8e7e95e0fcbb30b852297e210c4556d80f2fccef45f`. Ruta WSL: `/mnt/c/Estrategia SVM Quant/Datos/R18_2_resultados_20261228_222039/informe_R18_2.json`.
- Coincidencia exacta de métricas agregadas B0/C11/CALENDAR/ATR_MOVIL/R17/B0_PRE2 con informe R18.1 previamente recibido. SHA de script R18.2 e informe R18.1 recalculados y coincidentes. Contraste principal recalculado a partir de IS80. No se dispone aquí de predicciones por fila ni de PRE; no se reprodujo entrenamiento o bootstrap. Las pruebas de prefijo, paridad por fila y hashes de NPZ son declaraciones del informe WSL, no verificación independiente de sus bytes.
- Archivo y soporte común 6.449, 25 adicionales separados. Todas las filas de archivo LOCAL_MIX. Prefijos 2016–2024, PRE2_equal_B0_archive=true, model_refits=0, holdout_accessed=false. Cruces antes del ordenamiento: control 15, seleccionado 3. Reloj provisional, 2020–2024 retrospectivo.
- Potencia interna 2017–19 n=3888, MDE80 0,464296%; 100% simulada al 1% y 3% bajo supuestos condicionales, no garantía. Pesos MIX50 en 2020–23, MIX80 en 2024.

## Métricas agregadas (6.449 filas)

| Modelo | Pinball | MAE P50 (pip) | RMSE P50 | Cob80 % | Ancho80 | IS80 | Cob50 % | Ancho50 | IS50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 3.486450 | 9.5883 | 16.0913 | 81.563 | 29.9716 | 47.5247 | 53.062 | 14.9318 | 31.5424 |
| C11 | 3.566227 | 9.7646 | 16.2391 | 82.990 | 33.6040 | 48.6664 | 53.931 | 16.2749 | 32.3288 |
| CALENDAR | 5.284803 | 14.1748 | 19.3148 | 78.570 | 60.9806 | 73.8926 | 49.419 | 29.5950 | 47.7895 |
| ATR_MOVIL | 3.678557 | 10.0427 | 16.5135 | 79.315 | 31.7082 | 50.6198 | 49.636 | 15.1803 | 33.2379 |
| R17 | 3.486826 | 9.5620 | 16.0323 | 81.749 | 30.1569 | 47.6136 | 52.551 | 14.7966 | 31.5672 |
| B0_PRE2 | 3.486450 | 9.5883 | 16.0913 | 81.563 | 29.9716 | 47.5247 | 53.062 | 14.9318 | 31.5424 |
| Q_FASE252 | 3.475658 | 9.5666 | 15.8471 | 79.392 | 29.6087 | 47.2456 | 49.558 | 14.3154 | 31.4816 |
| MIX | 3.469985 | 9.5611 | 15.9042 | 80.354 | 29.6714 | 47.0955 | 50.070 | 14.3028 | 31.4393 |

## Contraste primario y protecciones

MIX vs Q_FASE252: IS80 +0,317826%; IC95 [−0,063148%; +0,703495%], IC98,333 [−0,140358%; +0,778960%]. LS ajustado <1% también con bloques 2 y 8 semanas. Ocho de once gates; fallan mínimo 1%, LI ajustado positivo y no ensanchar respecto al control. MIX vs B0 +0,903137% IS80 (contraste secundario, no permite promoción), Q_FASE252 vs B0 +0,587178% descriptivo. MIX vs B0 MAE mejora 0,284% y ancho mejora 1,001%, no cumplen márgenes secundarios de 1% y 2%. No afirmar mejora puntual ni estrechamiento.

| Fase | Cobertura B0 % | Q_FASE252 % | MIX % | Ancho B0 | Ancho control | Ancho MIX | Reducción IS80 MIX/control % |
|---|---:|---:|---:|---:|---:|---:|---:|
| TK | 82.367 | 79.505 | 80.356 | 25.879 | 25.900 | 25.796 | +1.0376 |
| TK+LD | 81.467 | 78.842 | 80.000 | 23.192 | 22.557 | 22.913 | +0.4107 |
| LD | 84.407 | 79.674 | 81.303 | 28.812 | 25.932 | 26.809 | -0.0054 |
| LD+NY | 78.081 | 79.953 | 80.421 | 42.570 | 48.556 | 46.102 | +0.0119 |
| NY | 81.473 | 78.992 | 79.690 | 29.519 | 25.249 | 26.873 | +0.3572 |

LD+NY n=1282: B0 cola superior 15,523%, MIX 10,998%, Q_FASE252 10,218%; MAE B0 15,5853, MIX 15,4139, Q_FASE252 15,3748. MIX ancho 46,1016 frente a B0 42,5696: mejora cobertura con mayor ancho. Frente al control local, IS80 MIX mejora solo 0,011932%. No promover subgrupos.

## Selección descriptiva de R≥40 pips (P50≥40, no alcance limpio)

| Método | Avisos | Aciertos | Precisión % | Sensibilidad % |
|---|---:|---:|---:|---:|
| B0 | 869 | 648 | 74.57 | 43.23 |
| Q_FASE252 | 1075 | 746 | 69.40 | 49.77 |
| MIX | 1006 | 712 | 70.78 | 47.50 |

Hay 1499 eventos de 6449 (23,24%). Más aciertos absolutos a costa de más avisos y menor precisión. No inferir superioridad a tasa de avisos distinta. Las alertas por P90 histórico de fase constan en JSON y son diagnósticas, sujetos a ≥30 eventos y ausencias y comparabilidad de tasa ±2 pp.

25 adicionales: cobertura80 B0 76%, control y MIX 80%; IS80 respectivamente 77,1873 / 75,3366 / 75,8448. No mezclar con archivo.

## Cierre

Cerrar hipótesis MIX por insuficiencia práctica, con potencia estimada suficiente; no equivale a demostrar que toda calibración sea inútil. No seleccionar Q_FASE252 retrospectivamente como nuevo C122. No encadenar modelos entre R18.2 y R18.3. Ninguna apertura de 2025–26, dirección o backtesting. Siguiente diseño independiente: R18.3 distribución de regresión cuantílica, según Astra pp.13–15. Preparación no autoriza ejecución.
