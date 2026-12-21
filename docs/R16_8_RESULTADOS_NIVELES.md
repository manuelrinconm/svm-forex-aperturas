# R16.8 — Distancias a niveles normalizadas por amplitud esperada

## Dictamen
NO ADOPTAR. Ningún candidato cumple el protocolo registrado en d6dbf25de4b9707e4dd43d9bf9bcea8615887417. No hay evidencia suficiente de que estas características mejoren la asimetría bilateral frente a la referencia simétrica o al calendario. Esto no demuestra imposibilidad de predecir asimetría.

## Diseño
A = máximo de la fase menos apertura; B = apertura menos mínimo de la fase; R=A+B. 11.237 fases elegibles EURUSD BID M1 2016–24; evaluación walk-forward anual 2020–24, 6.449 fases. Se usa Open de la primera vela de la fase, sin HLC de esa vela. C122 P50 RAW fuera de muestra; 2017–19 reconstruidos con cinco cuantiles ordenados, entrenados solo en años precedentes. 14 distancias/posiciones de niveles de fases, días y semana, normalizadas por amplitud prevista R50 o ATR, calendario y controles de escala. Regresión logística regularizada y HGB; escenario conjunto por ponderación de la orientación histórica, manteniendo magnitud y amplitud. SYM fija probabilidad de orientación en 0.5, CAL usa frecuencia histórica por fase y duración. SYM no implica que cada trayectoria simulada tenga A=B. No se consultan 2025–26.

## Resultados agregados
| Modelo | Brier dominancia | Pinball bilateral | Brier conjunto | MAE bilateral pips | AUC |
|---|---:|---:|---:|---:|---:|
| SYM | 0.250000 | 3.520333 | 0.451152 | 10.0014 | 0.5000 |
| CAL | 0.249613 | 3.516160 | 0.450805 | 9.9880 | 0.5185 |
| LOG_ATR | 0.250189 | 3.518975 | 0.451088 | 10.0007 | 0.5171 |
| LOG_R50 | 0.250205 | 3.519311 | 0.451107 | 10.0024 | 0.5179 |
| HGB_ATR | 0.252519 | 3.527108 | 0.451860 | 10.0338 | 0.5118 |
| HGB_R50 | 0.252261 | 3.524837 | 0.451590 | 10.0265 | 0.5170 |

LOG_R50 vs SYM: pinball −0.001022 (0.029% reducción), IC simultáneo [−0.007966, 0.005616]. HGB_R50 vs HGB_ATR: pinball −0.002271 (0.064% reducción), IC [−0.011058, 0.006820]. CAL supera ambos candidatos en las tres métricas principales. HGB_R50 deteriora Brier de dominancia vs CAL con IC ajustado [0.000234, 0.005145]. 0/18 contrastes superan el gate (reducción ≥1%, IC ajustado favorable y ≥4/5 años favorables). Bootstrap emparejado circular por bloques de cuatro semanas dentro de año, 5.000 réplicas, Bonferroni 18.

## Integridad y limitaciones
14/14 variables cubren 11.237 fases; hashes de fuente y prueba de prefijo PASS; paridad SIM_R50/R13.3, discrepancia máxima 4.76e-13. La primera ejecución utilizó mediana directa al reconstruir 2017–19; se detectó que D1 ordena cinco cuantiles y se repitió con esa regla antes del dictamen. Se conserva primera ejecución como diagnóstico y no se ajustaron los criterios. La orientación pondera escenarios, no aprende una nueva amplitud ni una nueva magnitud del desequilibrio. No se comprueba latencia real, rentabilidad, Bid/Ask ejecutable ni prospectiva. La prueba es histórica y exploratoria; 2025–26 no se reutilizaron. La evidencia nula se limita a estas variables, modelos y fechas.

## Continuidad
Conservar los modelos anteriores. R16.9: momentum con signo normalizado por volatilidad/amplitud prevista, con controles idénticos y contraste incremental. R16.10: semivarianzas y asimetría robusta. R16.11: régimen con signo. No exigir calendario económico.
