# R16.10 — Resultados: semivarianzas y asimetría realizada
NO ADOPTAR. Protocolo f13a5dbf5055edfea8f73bac12081855d24712ed. 0/48 contrastes PASS; 0/4 candidatos. Modelos congelados sin cambios.
## Diseño
11.237 fases EURUSD BID M1 2016–24; 6.449 evaluadas walk-forward anual 2020–24. SEMI 15 características de raíz semivarianzas positiva/negativa, desequilibrio cuadrático y skews robustas Q25–75/Q10–90 en 4h,24h,5 fechas FX cerradas. Retornos cierre-cierre M5 UTC completas consecutivas, sin puente de huecos. COMB añade 9 variables de A/B/share de fase previa, última del mismo tipo y media de últimas cinco del mismo tipo. Escalas ATR o R50 RAW C122 causal. LOG y HGB fijos con controles BASE sin bloque, CAL y SYM. Escenarios coherentes R16.9, orientación únicamente. Cobertura de variables 4h: 10765/11237; 24h:8939/11237; las demás 11237. Mediana de entrenamiento LOG; HGB faltantes nativos. No etiquetas 2025–26.
## Resultados agregados
| Modelo | Brier dirección | Pinball | Brier conjunto | MAE pips | AUC |
|---|---:|---:|---:|---:|---:|
| SYM | .250000 | 3.520333 | .451152 | 10.001373 | .500000 |
| CAL | .249613 | 3.516160 | .450805 | 9.987978 | .518507 |
| LOG_BASE | .249770 | 3.517166 | .450892 | 9.994641 | .520880 |
| LOG_SEMI_ATR | .250102 | 3.518495 | .451045 | 10.003169 | .518711 |
| LOG_SEMI_R50 | .250030 | 3.518224 | .451036 | 10.003339 | .520153 |
| LOG_COMB_ATR | .250471 | 3.519609 | .451171 | 10.009769 | .513452 |
| LOG_COMB_R50 | .250479 | 3.519668 | .451195 | 10.009877 | .513946 |
| HGB_BASE | .253017 | 3.529827 | .452282 | 10.044611 | .514097 |
| HGB_SEMI_ATR | .252245 | 3.530707 | .452227 | 10.045551 | .515075 |
| HGB_SEMI_R50 | .252781 | 3.530856 | .452229 | 10.046197 | .512385 |
| HGB_COMB_ATR | .252207 | 3.528091 | .451921 | 10.034693 | .513481 |
| HGB_COMB_R50 | .252714 | 3.524857 | .451666 | 10.029786 | .509586 |

CAL sigue primero en tres métricas principales. LOG_SEMI_R50 vs SYM: pinball −.002109 (0.0599% reducción), IC ajustado [−.009253,.005452], 3/5 años. HGB_COMB_R50 vs HGB_BASE: pinball −.004970 (0.1408%), IC [−.022199,.011424], 4/5; Brier conjunto −.000617 (0.1363%), IC [−.002408,.001017], 4/5. Comparación HGB_COMB_R50 vs CAL Brier orientación +.003101, IC [.000393,.005810], 0/5 favorables. HGB_SEMI_R50 también deteriora Brier dirección vs CAL (+.003169, IC [.000563,.006134]); LOG no obtiene mejora frente a CAL ni BASE. Diferencias COMB/SEMI entre sí descriptivas, no contraste primario. 48 contrastes con 5000 bootstrap circular 4 semanas dentro de año, Bonferroni 48; gate reducción >=1%, IC superior <0, >=4/5 años en cada contraste.
## Verificación y limitaciones
Hashes, cronología, paridad A+B=R, prefijo con HLC actual neutralizados y reflexión PASS; sintéticas retornos constantes, huecos M5 y signo PASS. Primera prueba sintética se detuvo por redondeo 1.586e-16 de skew, se ajustó exclusivamente tolerancia absoluta a 1e-12 antes de leer datos; no se alteró protocolo ni criterios. Paridad SIM_R50 4.760636e-13. BASE, CAL, SYM replican R16.9. Resultados exploratorios históricos; no prueba imposibilidad de asimetría, ni rentabilidad, ni latencia; 2025–26 ya se usaron en experimentos anteriores y no son holdout virgen de todo proyecto. Se pondera orientación, no nueva magnitud de desequilibrio. Se conserva scores sin cotizaciones crudas.
## Continuidad
R16.11 regímenes direccionales (eficiencia con signo, interacción con volatilidad, medias y calendario de fin de mes). R16.12 indicadores técnicos; R16.13 integración de evidencia; R16.14 validación independiente con datos nuevos. No se sustituye modelo congelado ni se autoriza operativa.