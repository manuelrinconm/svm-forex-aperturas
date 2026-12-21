# R16.11 — Regímenes direccionales: dictamen
NO ADOPTAR globalmente ni por régimen. Protocolo 46f6d72b241047e9af6dcbbba9a318ac0fb8d6b1; 0/96 contrastes PASS, 0/8 gates. Modelos congelados sin cambios.
## Diseño
11.237 fases EURUSD BID M1 2016–24, 6.449 evaluadas walk-forward 2020–24, 6.438 sin empate. 17 variables de eficiencia firmada y absoluta 4h/24h M5 y 5/20 fechas FX completas, razones RMS e interacciones, distancias SMA20/200 y pendiente SMA20, días hábiles restantes del mes y fin de mes. LOG/HGB fijos, normalización ATR/R50 RAW C122 OOF, controles CAL/SYM/BASE. Mismas parejas y escala de amplitud R16.10; solo aprende orientación. Regímenes definidos por E20d >=.30 alcista, <=−.30 bajista, resto lateral. Cada modelo entrenado globalmente, evaluación condicional sin selección posterior ni ajuste del umbral. 96 contrastes Bonferroni, 5000 réplicas bootstrap circular 4 semanas dentro de año; gate 12 contrastes por candidato y ámbito, mejora >=1%, IC superior <0, >=4/5 años favorables, >=200 casos y >=20/año.
## Global
| Modelo | Brier dirección | Pinball | Brier conjunto | MAE | AUC |
|---|---:|---:|---:|---:|---:|
| SYM | .250000 | 3.520333 | .451152 | 10.001373 | .500000 |
| CAL | .249613 | 3.516160 | .450805 | 9.987978 | .518507 |
| LOG_BASE | .249770 | 3.517166 | .450892 | 9.994641 | .520880 |
| LOG_ATR | .249917 | 3.517258 | .450941 | 9.995889 | .521655 |
| LOG_R50 | .249877 | 3.517432 | .450949 | 9.996105 | .522192 |
| HGB_BASE | .253017 | 3.529827 | .452282 | 10.044611 | .514097 |
| HGB_ATR | .253308 | 3.532017 | .452408 | 10.048190 | .507201 |
| HGB_R50 | .253333 | 3.532667 | .452530 | 10.053888 | .507634 |
LOG_R50 vs SYM pinball −.002901 (0.0824%), IC [−.009745,.004066], 4/5. CAL supera candidatos en tres métricas principales, no en AUC. 
## Regímenes
| Régimen | n | sin empate | A>B observado | Brier CAL | Brier LOG_R50 | Brier HGB_R50 |
|---|---:|---:|---:|---:|---:|---:|
| Alcista | 876 | 875 | 48.2286% | .250076 | .249585 | .254555 |
| Bajista | 1084 | 1084 | 49.8155% | .250421 | .249403 | .249611 |
| Lateral | 4489 | 4479 | 51.0159% | .249327 | .250049 | .253995 |
Bajista LOG_R50 vs CAL Brier −.001018 (0.4065%), IC [−.003405,.000994], 5/5; pinball −.006773 (0.2025%), IC [−.017453,.002876], 4/5; Brier conjunto −.000519 (0.1173%), IC [−.001659,.000464], 4/5. HGB_R50 bajista vs HGB_BASE Brier −.003315 (1.3107%), IC [−.010792,.005017], 5/5; vs CAL −.000810 (0.3233%), IC [−.004950,.004073], 4/5. HGB_ATR bajista descriptivo Brier .248471 y pinball 3.325585 vs CAL .250421 y 3.344848, AUC .549595, no candidato primario, no inferencia de adopción. HGB_R50 vs CAL lateral deteriora Brier +.004668, IC [.001098,.008429] y pinball +.020945, IC [.001924,.042459]. Señal condicional bajista exploratoria e insuficiente incluso frente a BASE; no ajustar ni desplegar. Todos cumplen mínimo de muestra. Las frecuencias A>B por régimen son descriptivas, no implican retorno de cierre ni efecto significativo.
## Verificación
Hashes, cronología, A+B=R, prefijo, reflexión y sintéticas tendencia/constante/hueco PASS. Paridad SIM_R50 4.760636e-13; referencias globales idénticas R16.10. Cobertura 4h 10765, 24h 8939, razón/interacción 8933, SMA200 10577; restantes 11237. Sin 2025–26, sin rentabilidad ni latencia. 2025–26 ya usados en otros experimentos; no virginidad global. Subgrupos definidos por eficiencia de 20 días, no todos los regímenes posibles; no causalidad económica. Se preservan los resultados por fase y año, sin cotización M1.
## Continuidad
R16.12 indicadores técnicos direccionales por familias (DMI/ADX, RSI/ROC, MACD/medias, Kaufman, Aroon/estocástico/CCI); distinguir información incremental de redundancia con R16.9–11, protocolo previo y corrección múltiple. R16.13 integración de evidencia válida, R16.14 validación independiente con nuevos datos. No operativa ni sustitución de modelos congelados.