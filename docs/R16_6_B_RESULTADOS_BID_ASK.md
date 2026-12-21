# R16.6-B — ¿BID+ASK aporta asimetría predictiva incremental?
Protocolo previo: b3bbfe30d5096776525984c95d9f9a1ec06bcc54. Ejecución local en workspace, fuentes EURUSD M1 2016–24; evaluación anual expansiva 2020–24. No ajuste ni evaluación 2025–26. ZIP de usuario verificado (5 archivos, SHA256SUMS); 3.367.054 minutos paired; 185 BID-only, 118 ASK-only; cero diferencias negativas en aperturas/cierres. Recibos ASK no son certificación independiente de reloj/ticks. La extracción fue ejecutada en Ubuntu por Manuel.
## Resultados
| minutos | n común | Brier LOG BID | LOG BID+ASK | HGB BID | HGB BID+ASK | MAE SYM (pips) | MAE BID | MAE BID+ASK |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|5|6440|.250124|.251262|.250549|.251422|9.4770|9.5262|9.5261|
|15|6440|.250342|.251686|.251848|.252127|8.8725|8.9220|8.9283|
|30|6439|.250315|.251127|.252749|.252097|7.9946|8.0347|8.0147|
|60|5905|.250665|.250333|.251165|.250160|6.5027|6.5066|6.5165|
Brier en eventos exclusivos a distancias iguales 10/20/30 desde cierre observado (control .25); MAE bilateral de A/B desde apertura original al fin de fase. Contrastes utilizan ponderación por fase. 0/48 contrastes y 0/12 gates. No adoptar BID+ASK. A 60 min LOG BID+ASK acc 52.779%, AUC .528019; HGB BID+ASK AUC .530081, accuracy 52.088%; mejora condicional HGB vs BID 0.393% (IC ajustado de diferencia de Brier [-.002763,.000935], 4/5 años), no supera 1% ni IC. A 30min MAE mejora 0.020 pips vs BID (IC [-.0535,.0107]), pero no vs SYM. La menor incertidumbre con tiempo observado no prueba dirección futura.
## Alcance y límites
Comparación común: 9,9,10,12 exclusiones en 5/15/30/60 respectivamente. BID recibe las mismas ventanas y estadísticas de cuerpo/rango; ASK agrega 39 variables derivadas del diferencial, excluye mid_body. Se calcula probabilidad condicional directamente del clasificador reflejado (a diferencia de recuperar la condicional de la masa conjunta cuando ésta sea cero); diferencia conjunta conserva masas ninguna/ambas del histórico simétrico. Control mediano de futuro se proyecta a extremos de sesión conocidos. No se auditó independientemente el ASK original, sólo recibos y salida del extractor; no se estudian ticks simultáneos, profundidad, flujo de órdenes ni costes de ejecución. Prueba histórica reutilizada, no conclusión universal ni nueva estrategia. Se limita a las variables y modelos probados.
## Recomendación
Cerrar esta variante de spread M1 como no adoptada. No cambiar predictor congelado. Siguiente línea propuesta: estudiar evidencia verdaderamente nueva, por ejemplo relaciones causales entre EURUSD y otros pares sincronizados, o ticks BID/ASK sincronizados si están disponibles; mantener objetivos originales A/B y comparación frente a simétrico. No reoptimizar indiscriminadamente el histórico.
## Reproducción
Desde workspace con fuentes certificadas y R16_6/entrada (ZIP de usuario): python R16_6/contrastar_bid_ask.py. Se incluyen auxiliares R16.3/4/5, resultados, log, recibo y protocolo en GitHub; fuentes y variables por fase no incluidas.
