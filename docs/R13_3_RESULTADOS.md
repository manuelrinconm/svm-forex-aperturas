# R13.3 — Dictamen: orientación e intensidad bilateral
19 diciembre 2026. [Protocolo](R13_3_PROTOCOLO.md) registrado en 0680df04928631530347fce90201d372084a5a22. Código 0aff301333f65b9ad24951f276c2981a4f2d11ec. Cinco fases completas por día, incluyendo traslapes. 11.237 elegibles 2016–24; cinco evaluaciones walk-forward 2020–24, 6.449 fases. Sin consultar etiquetas ni precios posteriores a 2024; R12 permanece congelado.

## Método y verificaciones
U y D son excursiones desde apertura hasta extremos completos. R=U+D, A=(U−D)/R. Intensidad |A| y dirección sign(A) se estudian separadamente. R y |A| de cada escenario de SIM_R50 se conservan exactamente en las tres variantes. Cada par simulado tiene dos orientaciones y se modifica solamente su masa relativa. CAL usa frecuencia histórica suavizada fase/duración; LOG regresión logística fuertemente regularizada con las 19 señales R13.1 y calendario; COND añade magnitud absoluta y amplitud relativa del escenario, usando los valores simulados en emisión. Ajustes únicamente anuales expansivos; historia de pares actualizada solo con fases cerradas. La intensidad HGB usa C11, calendario, ATR y valores absolutos de los descriptores R13.1. Pruebas sintéticas de reflexión, simetría, masas y CRPS PASS. Prefijo R13.1 PASS. Paridad de cuantiles SIM_R50 registrados U/D máximo 4,76e-13 y R 5,68e-14 pips PASS. Se repitió la ejecución para eliminar el error de punto flotante en el empate p=0,5 antes de calcular AUC/acierto; criterios y modelos sin cambios.

## Resultados
| Modelo | Pinball bilateral | MAE mediana (pips) | CRPS | Brier alcance | AUC dirección | Acierto dirección | Diferencia absoluta mediana U/D (media pips) |
|---|---:|---:|---:|---:|---:|---:|---:|
| SIM |3,520333|10,001373|7,151323|0,142979|0,5000|50,00%|0|
| CAL |3,516160|9,987978|7,142312|0,142805|0,5185|52,03%|1,275|
| LOG |3,514285|9,980751|7,137982|0,142670|0,5362|52,92%|1,628|
| COND |3,514325|9,980978|7,138004|0,142672|0,5363|52,90%|1,630|

LOG mejora 0,172% pinball; 0,206% MAE, cobertura 80% de 79,69%, igual que SIM. Brier dirección 0,249145 frente a 0,250000. Los tres candidatos mejoran pinball puntualmente en los cinco años. LOG frente a SIM Δ pinball −0,006048, IC95 nominal [−0,010909,−0,001183], simultáneo 99,1667% [−0,012550,+0,000706]. Frente a CAL −0,001876, IC simultáneo [−0,008349,+0,004587]. COND no aporta una mejora relevante frente a LOG. Ninguno supera criterios preespecificados; ausencia de deterioro claro por lado no prueba equivalencia. Brier de alcances promedia eventos de 10/20/30/40 pips por lado, sin medir su orden ni costos. La mediana de U y D de un pronóstico conjunto no debe sumarse para inferir mediana R; se preservan las sumas de escenarios, no esa identidad de cuantiles.

## Intensidad de asimetría
| Modelo | MSE intensidad | Brier intensidad ≥0,5 |
|---|---:|---:|
| Histórico |0,089346|0,245963|
| HGB |0,089841|0,248211|

Δ MSE +0,000495, IC simultáneo [−0,000182,+0,001232]. Δ Brier +0,002248, IC95 nominal [+0,000772,+0,003661]. No hay evidencia para alterar intensidad de pares. La orientación tampoco supera el gate. La asimetría introducida es pequeña (diferencia absoluta media de medianas 1,63 pips) y no se acredita superioridad fiable. Conservar SIM_R50 vigente. Estas son pruebas exploratorias retrospectivas sobre años ya estudiados; no equivalen a predicción prospectiva, ni a rentabilidad.

## Siguiente paso propuesto
R13.4: comprobar si existe un subconjunto preapertura en el que las señales direccionales compactas permiten una asimetría útil. Fijar una política selectiva causal con abstención (mantener SIM fuera del subconjunto), cobertura y comparaciones contra CAL y SIM con corrección. No redefinir la ventana de la fase ni elegir subgrupos por resultados realizados. Si no ofrece señal incremental material, cerrar la línea preapertura como no demostrada; considerar, por separado, actualización después de apertura solo con autorización explícita. Antes de afirmar capacidad fiable se requieren nuevos datos temporalmente no utilizados.

## Reproducción
Desde directorio que contiene las entradas previas R09_1_tensores, R09_distribucion, R10_1, R10_5, R12_2/tmp y R13_2/estudiar_direccion.py:
```bash
python R13_3/distribucion_asimetrica.py --smoke
python -u R13_3/distribucion_asimetrica.py --root . --out R13_3/resultados
```
CSV agregados, configuración, log y código en el paquete de resultados; no incluye cotizaciones ni pesos. 
