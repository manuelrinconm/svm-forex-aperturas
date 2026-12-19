# R11.2 — Resultado de referencia
19 diciembre 2026. Protocolo previo 8067c45b21d404407f156b8daa06d6715259408c. 5150 fases de 2021–24, 32 eventos marginales por fase. Paridad alcance R10.6 y prefijo causal de histórico PASS. Historia 45–252 cierres elegibles misma fase/duración, ninguna combinación sin hit. 2025–26 excluidos. Réplica Ubuntu completada; adenda.
| Etiqueta | Modelo | Brier | Brier U | Brier D | pmean | observado |
|---|---|---:|---:|---:|---:|---:|
|Seguro|HIST|.052308|.053695|.050921|.059949|.058095|
|Seguro|FACT_ATR|.052401|.053812|.050989|.057812|.058095|
|Seguro|FACT_SIM|.052205|.053771|.050638|.056169|.058095|
|Posible|HIST|.052831|.054330|.051331|.060570|.058732|
|Posible|FACT_ATR|.052927|.054454|.051400|.058390|.058732|
|Posible|FACT_SIM|.052727|.054410|.051044|.056728|.058732|
Seguro FACT_SIM vs HIST -.000104 [-.000267,.000059]; U .000076 [-.000272,.000405], D -.000283 [-.000571,.000027]; vs FACT_ATR -.000196 [-.000280,-.000113]. Posible vs HIST -.000103 [-.000270,.000062]; vs FACT_ATR -.000200 [-.000285,-.000117]. Gate ADOPTAR=False (sin mejora robusta respecto a HIST); conservar HIST como referencia de alcance limpio y FACT_SIM como contraste experimental, mantener SIM_R50 para excursiones. Brier pHit histórico .149085, ATR .142014, SIM .140206; Brier condicional histórico solo alcances .151911. No confundir pHit con pClean. 
Resultados seguros tolerancia 20%, ambos lados agrupados, cada uno 10300 casos:
| Objetivo | pmean FACT_SIM | observado | Brier HIST | Brier FACT_SIM |
|---:|---:|---:|---:|---:|
|10|.173263|.181262|.148698|.149534|
|20|.126952|.131942|.114093|.114020|
|30|.072974|.075243|.068903|.067843|
|40|.042039|.042233|.039980|.039075|
No selección posterior de objetivo/tolerancia; diagnóstico de probabilidades marginales por sentido, no resultado económico. Mejora descriptiva de pHit no se traduce en robusta del evento limpio; falta investigar información incremental sobre pClean|Hit. R11.3: comparar modelos condicionales con pHit fijo, objetivos fijos y objetivo causal percentil histórico (R09.8), etiquetas M1 acotadas y validación cronológica. No modificar V3.1. Datos reutilizados exploratoriamente. Script predecir_alcance_limpio.py SHA256 01a48cfcc9d7c29f3f547f0065d2d184fc7bfbdfbdf518017af9dd9a2c27ba04. Entradas R11.1 objetivos.csv.gz, R10.6 predicciones.csv; salidas resultados_R11_2. El prefijo verifica histórico, no reentrena D1.

## Réplica Ubuntu
Paridad y prefijo PASS, 5150 fases. FACT_SIM seguro Brier .052207, posible .052730; HIST y FACT_ATR coinciden. pHit SIM .140148. Delta seguro vs HIST -.000101 [-.000264,.000060], vs FACT_ATR -.000194 [-.000274,-.000115]. Posible vs HIST -.000101 [-.000266,.000063], vs FACT_ATR -.000197 [-.000278,-.000119]. Gate ADOPTAR=False reproducido. Diferencias ligeras de entorno/pHit, no identidad bit a bit. Mantener HIST referencia y SIM_R50 amplitud.
