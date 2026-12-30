# R19.1 — Dictamen de cierre de entrenamiento interno

Fecha Colombia 2026-12-29. Recibido informe original `informe_R19_1.json`, SHA-256 `0471a9f8b37739f828f6f8c0c0705a5b4f9030a2931b3f6055f984c023f3d999`, ruta WSL `/mnt/c/Estrategia SVM Quant/Datos/R19_1_resultados_20261229_210152`. Estado **INTERNAL_OOF_COMPLETE**; training=true, fits=120, holdout_accessed=false, external_evaluation=false. Fuente autenticada 2006–2024, ajustes/emisiones limitados 2006–2019; emisiones internas OOF 2016–2019. sklearn 1.8.0. Los 24 bloques y conteos del JSON son idénticos a la transcripción original; parámetros exactamente iguales al prerregistro. Embargos 24/24, prefijos PRE1/PRE2 48/48 PASS, 68/31290 cruces crudos por PRE (0,2173%), cero negativos, todos los ajustes con >=100 casos. 206,36 s suma de bloques. No equivalen a capacidad predictiva.

## Custodia

| Archivo | SHA-256 |
|---|---|
| informe_R19_1.json (recibido y calculado) | 0471a9f8b37739f828f6f8c0c0705a5b4f9030a2931b3f6055f984c023f3d999 |
| emisiones_OOF.csv.gz (declarado en informe) | cab1e947407ae03e5f99fc33c7865fe4d23178262565bcfd152431172a7697ef |
| desenlaces_OOF.csv.gz (declarado en informe) | 60293434590d1a3bd06fdddcb93883610aedeafe266b14fc1f7c900af68499b3 |

No se han recibido los dos CSV; comprobar físicamente hashes, claves, esquemas, paridad EURUSD B0, unidades, cortes y etiquetas al preparar R19.2 en Ubuntu. 36505 filas elegibles PRE1 esperadas (5215 aperturas × 7), 34925 etiquetas observadas, 1580 faltantes; 31290 emisiones PRE2 de seis réplicas. EURUSD PRE2 fijo no disponible según recibo; mantenerlo como no disponible, no sustituir por B0_PRE2 reentrenado. Reloj/latencia provisionales. No imputar ni excluir pares por desenlace faltante.

## Siguiente

R19.1 cerrado documentalmente; verificación física de salidas pendiente al consumirlas. R19.2 distribuciones de L y controles según prerregistro: sin nuevos ajustes de modelos; historial causal de cocientes R/max(P50,0.1) de emisiones OOF anteriores resueltas, mínimo 100 por cada fase, hasta 252 fase actual o respaldo causal 500 par según regla original. Distribuciones empíricas coherentes de excedencia 10/20/30/40 pips; referencias ATR_DIST/FREQ252 y control FIJO según protocolo; diferenciar pronósticos originales de cuantiles de distribución y abstenciones de arranque. No generar resultados exteriores ni seleccionar ganadores hasta etapa aplicable. Solicitar autorización de preparación/ejecución. R19.3 potencia pendiente; no acceso 2025–26, sin dirección/backtesting. Mantener C122/B0 congelados y todas las hipótesis/gates.
