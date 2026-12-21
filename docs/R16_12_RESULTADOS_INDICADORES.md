# R16.12 — Indicadores técnicos direccionales: dictamen

**NO ADOPTAR.** 0/12 candidatos, 0/180 contrastes principales y 0/30 de ablación cumplen el gate. Ningún intervalo ajustado de los 210 contrastes tiene extremo superior negativo. El máximo skill descriptivo de los contrastes principales es 0.3085%, inferior al 1% preespecificado; 15 contrastes principales tienen extremo inferior positivo (deterioro). No se modifica ningún candidato congelado.

## Diseño y custodia
Protocolo previo: commit 246682f3401a7e422d8678d9f7068502cf4b7a01. EURUSD BID M1 certificado, 11.237 fases 2016–24, 6.449 fases walk-forward 2020–24 (6.438 sin empate). A=max−Open, B=Open−min; amplitud R=A+B. Se conserva R50 RAW C122 OOF y cada pareja de excursiones históricas; el clasificador solo modifica la probabilidad de orientación. 132 características (22 por marco M5/M15/M30/H1/H4/D1); 5 familias y ALL, LOG y HGB, normalizaciones ATR/R50, controles y ablaciones sin reajuste ni selección de parámetros. 36 modelos ajustados por año, 180 ajustes de orientación en total. 40 series de resultados incluyendo CAL/SYM y referencias REG R16.11. El tamaño de la familia inferencial fue 210, bootstrap circular emparejado 4 semanas por año (20.000 réplicas) y Bonferroni, IC simultáneos de nivel individual 99.97619%; estimación de colas extrema con resolución limitada. Gate: al menos 1% mejora, IC superior negativo, 4/5 años favorables y mínimo de muestra. R50 histórico de 2017–19 reconstruido solo con pasado.

## Resultados globales (menor error es mejor)
| Modelo | Brier dirección | Pinball bilateral | Brier conjunto | AUC |
|---|---:|---:|---:|---:|
| SYM | .250000 | 3.520333 | .451152 | .500000 |
| CAL | .249613 | 3.516160 | .450805 | .518507 |
| LOG_BASE | .249770 | 3.517166 | .450892 | .520880 |
| LOG_REG (R16.11) | .249877 | 3.517432 | .450949 | .522192 |
| LOG_FUERZA_R50 | .250201 | 3.518556 | .451045 | .516677 |
| LOG_MOM_R50 | .249950 | 3.517303 | .450889 | .520129 |
| LOG_TEND_R50 | .249803 | 3.516256 | .450762 | .523483 |
| LOG_EFIC_R50 | .250000 | 3.518617 | .451017 | .517548 |
| LOG_POS_R50 | .250148 | 3.516879 | .451002 | .521603 |
| LOG_ALL_R50 | .251286 | 3.522074 | .451551 | .519735 |
| HGB_ALL_R50 | .253518 | 3.532213 | .452527 | .512033 |
| LOG_TEND_ATR (descriptivo) | .249692 | 3.515759 | .450722 | .524349 |

LOG_TEND_R50 lidera los 12 candidatos en las tres pérdidas principales, pero frente a SYM su mejora pinball es 0.1158%, delta −.004077, IC ajustado [−.011310,.002169], favorable 4/5 años. Brier dirección delta −.000197, IC [−.001833,.001279], 3/5; Brier conjunto delta −.000390, IC [−.001179,.000305], 5/5. Frente a CAL: dirección empeora +.000190, pinball +.000095; conjunto mejora apenas −.000042, IC [−.000853,.000810]. Frente a LOG_BASE: dirección +.000033, pinball −.000910, conjunto −.000130; sus IC cruzan cero. Frente a LOG_REG pinball −.001176, IC [−.006726,.004860]. La versión ATR de tendencia es descriptivamente mejor en pinball y AUC, no es un vencedor confirmatorio. Su AUC .524349 no equivale a probabilidad de alcanzar un objetivo ni a rentabilidad. Ninguna ablación identifica aportación incremental demostrable; ALL no mejora los controles.

## Límites y verificación
Las familias FUERZA, EFIC y POS son adimensionales y por construcción sus versiones ATR/R50 son idénticas. Su contraste de superioridad de escala es estructuralmente imposible, una limitación del gate previo; se mantiene sin modificación retrospectiva. Aun excluyendo ese contraste redundante, ninguno supera el 1% ni logra superioridad ajustada contra SYM/CAL/BASE/REG. Las seis temporalidades se combinan, no se hizo ranking por temporalidad ni por indicador individual. ROC10 representa diferencia de precio en pips normalizada, no ROC porcentual convencional. Resultado negativo para esta especificación y universo, no prueba de imposibilidad general ni de saturación de toda información OHLC. No se evalúan señales posteriores a la apertura; tampoco rendimiento económico. No se consultaron etiquetas 2025–26 en este experimento; ese período ya se utilizó en otras etapas, no es una reserva virgen global.

Hashes de fuentes, paridad A+B=R, correspondencia con REG, prefijo, reflexión, pruebas sintéticas y cronología PASS. Paridad SIM_R50 máxima 4.760636329592671e−13 pips. 128 atributos completos; cuatro D1 con warmup (11187,10577,11177,10552 observaciones válidas). Primer intento falló reflexión DMI antes de entrenar; corrección en ticks exactos y nueva ejecución PASS, ver NOTA_TECNICA y ambos logs.

## Continuidad
R16.13 integración de evidencia R16.1–12: distinguir asimetría por información ya observada durante sesión de predicción asimétrica del movimiento futuro; conservar R50 y referencias validadas, identificar qué candidato dinámico justifica validación. R16.14 evaluación independiente con fechas nuevas, o declarar evidencia insuficiente si no hay candidato. No agregar indicadores a producción ni repetir búsqueda por combinaciones retrospectivas.
