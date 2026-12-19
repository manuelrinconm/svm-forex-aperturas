# R10.2 — Resultado de referencia, medianas bilaterales independientes

19 diciembre 2026. [Protocolo congelado](R10_2_PROTOCOLO.md), commit f8faa0f703a392b7ea68653475075f02d20138b1. 6449 fases 2020–24, de 11237 elegibles 2016–24. Entrenamientos 4788/6087/7387/8644/9936; evaluaciones 1299/1300/1257/1292/1301. Paridad de metadatos y rango entre etiquetas R10.1, muestras, C122 y referencia R09-D1. No etiquetas 2025–26 ni nuevas búsquedas de parámetros. Réplica Ubuntu registrada en apéndice. 

| Modelo | MAE conjunto | MAE U | MAE D | RMSE conjunto | Sesgo U | Sesgo D | MAE suma | Sesgo suma |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CAL | 10.4834 | 10.4102 | 10.5565 | 16.5311 | -3.8589 | -4.1534 | 12.6963 | -8.0123 |
| ATR_FIJO | 10.0329 | 10.0008 | 10.0650 | 15.5277 | -3.1727 | -3.3084 | 10.3529 | -6.4811 |
| ATR_MOVIL | 10.0611 | 10.0344 | 10.0879 | 15.5084 | -2.9925 | -2.9415 | 10.2179 | -5.9340 |
| HGB_C11 | 10.0637 | 10.0129 | 10.1145 | 15.7253 | -3.3924 | -3.6733 | 10.4885 | -7.0657 |
| HGB_C122 | 10.0401 | 9.9907 | 10.0895 | 15.6571 | -3.3804 | -3.5407 | 10.2931 | -6.9210 |
| R50_MITAD | 10.0248 | 9.9797 | 10.0699 | 15.2607 | -1.9716 | -1.8780 | 9.6626 | -3.8496 |

Todas las métricas anteriores en pips. Mediana condicional minimiza error absoluto y no obliga a sesgo medio cero; suma de medianas marginales no equivale a mediana del total. R50_MITAD predice el mismo número en ambos sentidos, no predice dirección. IF rango pronosticado se reparte a la mitad conserva el rango P50 D1; no presupone que las excursiones realizadas sean iguales.

Diferencias emparejadas e IC95% nominales, 5000 bloques circulares de cuatro semanas por año. Negativo favorece primer modelo:

| Modelo vs referencia | MAE conjunto [IC] | MAE U [IC] | MAE D [IC] |
|---|---|---|---|
| C11 vs ATR_MOVIL | +.0026 [-.0371,.0447] | -.0214 [-.0758,.0311] | +.0266 [-.0439,.1183] |
| C122 vs ATR_MOVIL | -.0211 [-.0604,.0235] | -.0437 [-.0914,.0042] | +.0016 [-.0705,.0866] |
| C122 vs CAL | -.4433 [-.6111,-.3038] | -.4195 [-.5973,-.2559] | -.4670 [-.6643,-.3073] |
| C122 vs C11 | -.0236 [-.0595,.0130] | -.0223 [-.0789,.0348] | -.0250 [-.0736,.0226] |
| C122 vs R50_MITAD | +.0153 [-.0192,.0505] | +.0109 [-.0410,.0629] | +.0196 [-.0369,.0760] |
| ATR_MOVIL vs ATR_FIJO | +.0282 [.0097,.0473] | +.0336 [.0052,.0631] | +.0229 [-.0005,.0468] |

Gate preespecificado contra ATR_MOVIL C11 FAIL, C122 FAIL: no hay mejora robusta en MAE conjunto. Sí hay señal de escala frente a CAL: C122 mejora 4.23%, no se puede atribuir a pronóstico del reparto bilateral. C122 mejora ATR_MOVIL en tres años de cinco (2021,2023,2024) y tres fases de cinco (LD+NY, TK, TK+LD), no en todos. El reparto igual tiene MAE conjunto menor descriptivamente, sin diferencia concluyente frente a C122. C122 P50 cobertura marginal U=48.55%, D=48.98%; referencia de mitad del rango U=53.65%, D=54.37%. No equivale a tasa de aciertos de dirección o probabilidad de primer alcance.

## Decisión preliminar

No promover regresión independiente C11 ni C122 como superior a ATR en este diseño. Conservar ATR_FIJO/ATR_MOVIL y R50_MITAD como controles; HGB_C122 independiente como comparador. No se demuestra que una representación predictiva conjunta sea imposible. Siguiente R10.3: probar un modelo coherente de escala anticipada y reparto S=U/R acotado a [0,1], evaluar contra el reparto fijo 0.5 manteniendo idéntica escala pronosticada, y separar la contribución de magnitud de reparto. R10.4 estudiará lado dominante; R10.5 distribución bilateral sin sumar cuantiles marginales. R09.8 de adversidad pendiente. Sin modificar V3.1 ni declarar validación prospectiva.

Reproducción: predecir_excursiones.py, SHA256 df4b2ea32deb61586d88b973ba1f4a11b0c033c0b7e5f67f42c7bc80c890103b; lee resultados_R10_1/excursiones.csv, resultados_R09_D1/predicciones.csv, muestras.csv/contexto.npz en R09_1_tensores; salida resultados_R10_2. Entorno referencia sklearn 1.8.0, numpy 2.3.5, pandas 2.2.3. Sin PyTorch ni datos adicionales. 

## Réplica Ubuntu, 19 diciembre 2026

Registro aportado por el propietario: mismos tamaños de pliegue y gate FAIL de ambos HGB (sin deterioro claro por lado, pero IC de MAE conjunto incluye 0). 

| Modelo | MAE conjunto | MAE U | MAE D | RMSE conjunto | Sesgo U | Sesgo D | MAE suma | Sesgo suma |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CAL | 10.4834 | 10.4102 | 10.5565 | 16.5311 | -3.8589 | -4.1534 | 12.6963 | -8.0123 |
| ATR_FIJO | 10.0329 | 10.0008 | 10.0650 | 15.5277 | -3.1727 | -3.3084 | 10.3529 | -6.4811 |
| ATR_MOVIL | 10.0611 | 10.0344 | 10.0879 | 15.5084 | -2.9925 | -2.9415 | 10.2179 | -5.9340 |
| C11 | 10.0555 | 10.0060 | 10.1050 | 15.7250 | -3.4503 | -3.6588 | 10.5071 | -7.1091 |
| C122 | 10.0439 | 10.0004 | 10.0874 | 15.6628 | -3.4085 | -3.5474 | 10.3064 | -6.9559 |
| R50_MITAD | 10.0248 | 9.9787 | 10.0709 | 15.2592 | -1.9490 | -1.8554 | 9.6631 | -3.8044 |

Delta de MAE conjunto e IC 95% nominal: C11 vs ATR_MOVIL -.0056 [-.0498,.0408]; C122 vs ATR_MOVIL -.0173 [-.0608,.0316]; C122 vs CAL -.4395 [-.6038,-.3023]; C122 vs C11 -.0117 [-.0466,.0230]; C122 vs R50_MITAD +.0191 [-.0141,.0528]; ATR_MOVIL vs ATR_FIJO +.0282 [.0097,.0473]. C122 vs ATR móvil, U -.0340 [-.0835,.0150], D -.0005 [-.0732,.0839]. Se reproduce la conclusión, no identidad fila a fila; las pequeñas diferencias de HGB y R50 pueden provenir del entorno y predicciones D1. No promover ajuste independiente. Próximo R10.3, aislar reparto U/R con escala pronosticada fija.
