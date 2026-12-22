# R17.3-A — resultados RAW15 (21-12-2026, Colombia)

Ejecutado tras prerregistro [R17.3-A](R17_3_A_PROTOCOLO_RAW15.md), commit protocolo 6b5a9aa5b8ef7a8e755a33840f052ea6da3c958f; código 383f1b806dbb8a932af242883eb3d7d672e9cc28, SHA256 316844b4dd724908927a375d7e2f731263c30aec26d133f632e9c43018bc325b. Self-test 6/6 PASS, ejecución real exit 0 una vez sin retoque. Versiones NumPy 2.3.5, pandas 2.2.3, sklearn 1.8.0. Fuente: copia reconstruida EURUSD BID 2016–24 de R16.15-C en workspace, no panel nuevo A4P. SHA tres artefactos verificados, 11.237/11.237 fases exactas, 224.391 M15 completas. No datos 2025–26. Tensor (11237,4,15,15), ventana fija UTC M15 estricta, 5 barras calentamiento. 24.117/25.264 emisiones OOF comunes (~95.46% global); 6162/6449 a 5/15/30 y 5631/5917 a 60. Cobertura mínima año/h 94.3516% y 93.8475% (2022). Inferior a 95% por año/h; status de cuatro h INCONCLUSIVE_COVERAGE. 0/8 contrastes, 0/4 gates, no adopción. 

| h | n | GEOM_R50 Brier | LAST15 Brier | RAW225 Brier | reducción RAW vs GEOM % (IC simultáneo) | reducción RAW vs LAST15 % (IC simultáneo) |
|---:|---:|---:|---:|---:|---|---|
| 5 | 6162 | .443405 | .456859 | .474759 | -7.0713 [-8.3580,-5.8403] | -3.9182 [-4.8625,-2.9895] |
| 15 | 6162 | .432001 | .444650 | .463107 | -7.2004 [-8.4047,-6.0361] | -4.1508 [-4.9728,-3.3109] |
| 30 | 6162 | .414258 | .427513 | .447860 | -8.1114 [-9.4304,-6.9877] | -4.7592 [-5.6322,-3.8942] |
| 60 | 5631 | .398202 | .404018 | .426041 | -6.9912 [-8.6848,-5.5459] | -5.4511 [-6.4686,-4.3866] |

Todos los 40 efectos por año/contraste negativos y los 8 IC simultáneos por debajo de 0 en cohorte común. Diagnóstico Brier algún alcance también desfavorable RAW225 a ambos controles en los cuatro h. No significa que GAF o CNN fracasen: evaluación MLP sobre matriz aplanada, no convolución ni imagen; inputs distintos y diferente número de pesos entre RAW225 y LAST15. Resultados retrospectivos condicionados a ventanas completas, no validez prospectiva. Magnitud futura desde C, no alcance final desde O ni orientación futura o retorno económico.

## Artefactos
Checkpoint privado [R17_3_A_checkpoint_RAW15.zip](https://chatgpt.com/library?file_id=libfile_7bce9861c7d8819181d607047d79fb49&account_id=personal), 6.279.063 bytes, SHA256 97c2cc6d7894425d77de5360cd92d058c06ffb27cacaaebba15f97f2c7f43d05. ZIP validado: informe_R17_3_A.json SHA256 ef9677f76c144c2ca3e92876bc058e2cba05962c93b91f11db9fa839928edbc3 y raw15_context.npz SHA256 c5298c582bd120810d869a98a0f7afc6ff8fbf3ae3bdc05719ce7850044cd385. NPZ contiene X y row_id, sin etiquetas; usar referencia R17.1 SHA original para etiquetas. No publicar NPZ en GitHub. 

## Siguiente acción
R17.3-B propuesto: estudiar GASF/GADF con el mismo tensor 15×15, misma cohorte y controles, sin relajar criterio de cobertura tras observar resultados. Con cobertura actual, cualquier conclusión se acota a comparación condicional exploratoria de representación; no puede superar gate operativo aunque mejore. Fijar protocolo antes de nuevos resultados; comparar RAW-CNN temporal/multicanal contra GAF-CNN con arquitectura/capacidad lo más equiparable posible, controlar LAST15/GEOM y declarar explícitamente diferencias. Ajuste normalización sólo en entrenamiento o por ventana pasada; no futuro, no buscar a posteriori ventanas, épocas, parámetros. Considerar prospectivamente tratar huecos con máscara o ventanas más cortas sólo como hipótesis separada, no rectificar retrospectivamente A. Sin modificación GEOM_R50, B1/B sigue bloqueado, S00–S06 independiente. Sin trading.
