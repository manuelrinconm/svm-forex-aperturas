# R16.9 — Momentum con signo: dictamen
NO ADOPTAR. Protocolo preespecificado en d8a287666de3ccadffdced5821b38a84fd5e5880. Ningún candidato supera el gate; 0/24 contrastes. No modifica modelos congelados.
## Diseño y cobertura
11.237 fases elegibles BID M1 2016–24, 6.449 evaluadas 2020–24 en cinco folds anuales. Once variables firmadas: 1/3/6/12/24 h (>=95% barras de reloj y ancla exacta), 1/5/20 días FX hábiles completos, día FX corriente, fase previa y última fase del mismo tipo. Cobertura exacta: 11236, 11074, 10778, 10159, 8951 para ventanas intradía; seis restantes 11237. Faltantes conservados; imputación mediana solo entrenamiento LOG, HGB tratamiento nativo. Normalización ATR o C122 P50 RAW fuera de muestra, reconstrucción 2017–19 con cinco cuantiles ordenados. Controles SYM (orientación 0.5), CAL (frecuencia histórica por fase/duración) y BASE (variables comunes sin momentum). Mismos escenarios, parámetros y métricas que R16.8. Se añade BASE para distinguir información incremental. Solo se cambia ponderación de orientación, no amplitud ni magnitud de desequilibrio.
## Resultados
| Modelo | Brier dominancia | Pinball bilateral | Brier conjunto | MAE | AUC |
|---|---:|---:|---:|---:|---:|
| SYM | 0.250000 | 3.520333 | 0.451152 | 10.001373 | 0.500000 |
| CAL | 0.249613 | 3.516160 | 0.450805 | 9.987978 | 0.518507 |
| LOG_BASE | 0.249770 | 3.517166 | 0.450892 | 9.994641 | 0.520880 |
| LOG_ATR | 0.249947 | 3.518178 | 0.451009 | 10.000340 | 0.518004 |
| LOG_R50 | 0.250120 | 3.518750 | 0.451061 | 10.002181 | 0.514965 |
| HGB_BASE | 0.253017 | 3.529827 | 0.452282 | 10.044611 | 0.514097 |
| HGB_ATR | 0.252040 | 3.527801 | 0.452063 | 10.037717 | 0.521929 |
| HGB_R50 | 0.252266 | 3.527052 | 0.451823 | 10.034614 | 0.520122 |

LOG_R50 vs SYM: pinball −0.001583 (0.0450% reducción), IC ajustado [−0.007335,0.004276], 2/5 años. LOG_R50 vs CAL: pinball +0.002590 (deterioro), 0/5 favorables. HGB_R50 vs HGB_BASE: Brier −0.000751 (0.2967% reducción), IC [−0.003875,0.002552], 4/5 favorables; pinball −0.002775 (0.0786% reducción), IC [−0.018767,0.014399], 3/5. HGB_R50 vs CAL dominancia +0.002654, IC ajustado [0.000043,0.005091]. CAL gana todas las métricas principales en el agregado. LOG_ATR no es candidato primario; descriptivamente tampoco supera CAL. AUC HGB_ATR 0.521929 no implica valor incremental robusto. Bootstrap 5000 réplicas circulares de cuatro semanas dentro de año; familia Bonferroni 24; gate >=1% mejora, IC favorable, >=4/5 años, todos los 12 contrastes por candidato.
## Verificación
Hashes de entradas, cronología, paridad A+B con R, prefijo en punto medio (HLC vela apertura neutralizados), reflexión PASS, pruebas sintéticas heredadas PASS. Paridad SIM_R50: 4.760636e-13. SYM y CAL replican R16.8. Se conserva scores.csv para auditoría, no contiene cotización M1. Resultados exploratorios, no causalidad económica, ni rentabilidad; 2025–26 no se usaron en este estudio; ya fueron evaluados en otros experimentos anteriores y no son holdout virgen global. No se ha probado latencia de apertura. No prueba imposibilidad general de asimetría. Limitación: solo orientación y modelos especificados; ausencia de información exógena.
## Siguiente
R16.10: semivarianzas positiva/negativa, desequilibrio de retornos cuadrados y asimetría robusta con cuantiles; contrastar valor incremental con las mismas referencias. R16.11: regímenes direccionales. R16.12: indicadores técnicos DMI/ADX, RSI/ROC, MACD/medias, Kaufman, Aroon/estocástico/CCI, prueba separada por familias, sin ajustar por resultado del holdout. R16.13 integración solamente de bloques con evidencia; R16.14 validación independiente con datos nuevos. No se altera el motor congelado.