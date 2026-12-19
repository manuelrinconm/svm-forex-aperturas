# R11.1 — Resultado histórico de referencia
19 diciembre 2026. Protocolo previo e0ef005b691312b314b9216adc4cae6b7ad39c20. 3.367.377 M1 originales, 3.367.239 utilizables, 138 cuarentenas fijas. SHA anual PASS, paridad 11637 completas R10.1 (11237 elegibles), 25 empates, paridad de F, minuto pico y cotas previas con V3.1 en 11612 no empates PASS. Pruebas sintéticas PASS. Reloj C03 EET/Helsinki provisional. Réplica Ubuntu completada; ver adenda.
## Ambos sentidos apilados, 23.274 casos por objetivo
| Objetivo | Alcance | Certeza 0% | Certeza 5% | Certeza 10% | Certeza 20% | Posible 20% | Condicional al alcance 20% seguro | Mediana A_sup pips al alcanzar |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|10|.5577|.0265|.0719|.1097|.1781|.1790|.3193|4.0|
|20|.2813|.0119|.0507|.0833|.1341|.1349|.4768|4.4|
|30|.1393|.0050|.0307|.0517|.0806|.0809|.5791|4.7|
|40|.0716|.0030|.0188|.0309|.0461|.0461|.6435|5.1|
Conteos alcance/seguro20: 12979/4144,6548/3122,3241/1877,1666/1072. No confundir probabilidad condicional con incondicional.
## Por fase: al menos un lado (diagnóstico secundario retrospectivo, no pronóstico direccional)
| objetivo | alcanza | seguro 0% | seguro 5% | seguro 10% | seguro 20% | posible 20% |
|---:|---:|---:|---:|---:|---:|---:|
|10|.8976|.0530|.1438|.2194|.3561|.3579|
|20|.5236|.0237|.1013|.1665|.2683|.2697|
|30|.2681|.0101|.0614|.1035|.1613|.1619|
|40|.1395|.0059|.0376|.0618|.0921|.0923|
Cotas conservadoras para unión (max de éxitos seguros, max de posibles). No indica qué lado habría que elegir antes de abrir. Extremo dominante retrospectivo 11612 no empates: sin adversidad segura .0381 (posible .0382), hasta 5% .1925, 10% .3219, 20% .5092 (posible .5092 redondeado). Mediana A_pre_sup 4.0 pips, ratio .1949. Los objetivos fijos son puntos diagnósticos, no reglas operativas; posterior no entra, retrocesos internos tampoco.
## Reproducción
caracterizar_adversidad.py SHA256 e9e4c297ade6214e1553c792406ce6038e62520258497b4b210a85d48815f2a1. Requiere R10.1 excursiones.csv y originales anuales o CSV largo que reproduzca exactamente los hashes anuales; modo archivo concatenado comprobado sobre fuentes archivadas, no se ha verificado el CSV largo del usuario. Salidas objetivos.csv.gz (sentinela -1 solo cuando hit=False), dominante.csv, tablas por fase/año/lado/elegibilidad y unión. Paridad V3.1 opcional. 2025–26 no evaluados. No cambiar V3.1. Próximo R11.2: referencias probabilísticas de alcance limpio, separar pHit y pClean|Hit, con objetivo percentil causal adicional y validación temporal. No seleccionar tolerancia según esta descriptiva sin prueba independiente.

## Réplica Ubuntu
CSV largo del usuario: SHA anual PASS 2016–24, mismas 138 cuarentenas y 3.367.239 válidas; pruebas sintéticas PASS; paridad R10.1 PASS; 11637 completas, 11237 elegibles, 25 empates. Todas las cifras impresas (objetivos, cotas por fase, dominante) idénticas a cuatro decimales. V3.1 opcional no ejecutada en Ubuntu (sí en referencia). No identidad bit a bit de archivos comprobada. 2025–26 no evaluados.
