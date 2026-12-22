# R17.3-B0E resultado y R17.3-C1 protocolo RAW direccional (22-12-2026)

## Inventario ampliado completado

Evidencia: consola Ubuntu compartida por Manuel, paquete offline SHA OK, 7/7 tests OK, 19 años leídos (2006–2024). Estado INVENTORY_COMPLETE_NO_TRAINING. Ruta `/mnt/c/Estrategia SVM Quant/Datos/R17_3_B0E_20261222_001306`, informe_R17_3_B0E.json e imagenes_RAW15_preapertura.npz, SHA NPZ `e134a158574892f4639e669bcafcb630b1d234c9baa457f781521bdab5361782`. Aún no recibimos NPZ ni JSON completos; estas cifras provienen de la consola. 24262 fases C122, 23253 imágenes completas (95.8412%), 1009 faltantes; 11237/11237 fases archivadas verificadas mediante SHA OHLC. Cobertura 2006–15 12088/12600 (95.9365%), 2016–19 4975/5188 (95.8944%), archivo OOF 2020–24 6169/6449 (95.6582%). Inventario no ajustó modelos ni utilizó predicciones C122.

Etiquetas con imagen (NONE/UP/DOWN/AMBIGUOUS):
| Objetivo | NONE | UP | DOWN | AMBIG |
|---|---:|---:|---:|---:|
| 10 | 15093 | 4004 | 4063 | 93 |
| 20 | 16539 | 3353 | 3337 | 24 |
| 30 | 18377 | 2469 | 2396 | 11 |
| 40 | 19823 | 1747 | 1678 | 5 |

Etiquetas en todas las fases (NONE/UP/DOWN/AMBIG): 10p 15729/4181/4257/95; 20p 17215/3516/3507/24; 30p 19160/2578/2512/12; 40p 20671/1821/1765/5. No confundir 23253 imágenes × 4 umbrales con observaciones independientes. El equilibrio direccional entre UP y DOWN no elimina el gran predominio NONE. No elegir umbral según frecuencia. En 2020–24 archivado, con imagen (NONE/UP/DOWN/AMBIG): 10p 3946/1157/1054/12; 20p 4507/854/799/9; 30p 5184/487/493/5; 40p 5612/253/303/1. Las etiquetas totales archivadas concuerdan con replay histórico; nueve imágenes adicionales por cobertura de antecedentes distinta (6169 frente a 6160), no afirmar igualdad total de ventanas fuera de fase.

## Protocolo C1 (congelado antes de observar predicciones)

Objetivo: determinar si las 15×15 características preapertura aportan información sobre alcance direccional limpio más allá de la última vela. **Primer control RAW aplanado mediante MLP, no CNN espacial ni GAF todavía.** Mantener los cuatro objetivos fijos, adversidad <=20% del objetivo hasta primer hit. Entrenamiento independiente de predicciones y características C122; sólo se hereda su universo causal de fases. HIST_TRAY excluido.

Comparadores:
- PHASE_2006: frecuencia histórica por fase/objetivo, Dirichlet uniforme +1 por clase, entrenamiento en todas las fases determinadas previas (con o sin imagen).
- LAST15_2006: MLP con 15 variables de última vela de la imagen, más 5 indicadores de fase.
- RAW225_2006: mismo MLP, 225 celdas aplanadas en orden temporal-característica, más 5 indicadores de fase.
- RAW225_2016: mismo RAW, etiquetas desde 2016, contraste de ampliación descriptivo.

Una red independiente por objetivo/año/modelo; no pesos de clases ni remuestreo (probabilidades naturales), MLP (32,), relu, Adam, alpha .01, batch 128, lr .001, 40 iteraciones fijas sin early stopping, semilla 173. Estandarizar por característica con media/desviación de ventanas de entrenamiento, aplicar clip [-8,8] y reutilizar para test, constantes con escala 1. RAW y LAST del mismo período utilizan las mismas filas de entrenamiento. MLP sólo entrena en imágenes completas y etiquetas determinadas. Etiquetas AMBIGUOUS (orden intrabar desconocido) no pueden tratarse como NONE: excluir de loss/fit por objetivo, contar explícitamente, emitir predicciones para ellas, excluir del promedio por fase sólo si todos los objetivos ambiguos. No imputar ventanas. Fases sin imagen: fallback frecuencia histórica del propio período; evaluación primaria incluye dichas fases, informe secundario sólo casos con imagen. Estas etiquetas usan BID, no declaran rentabilidad con costos. 

Walk-forward anual OOF 2020–2024 (6449 fases archivadas, predicción por objetivo, fechas idénticas), entrenar sólo desde 2006 o 2016 hasta end<=1 enero UTC del año evaluado (año estrictamente menor), sin escoger hiperparámetros mirando test. No 2025–26. No predecir retrospectivamente con pesos entrenados después de la fecha. 

Pérdida primaria: Brier multiclase suma de los tres componentes, promediar cuatro metas determinadas por fase, luego fases con peso igual. Contraste primario RAW225_2006 vs LAST15_2006; reducción 1-loss_RAW/loss_LAST, IC95% bootstrap pareado 10.000 réplicas por año en bloques circulares de 4 semanas, seed173. Gate conjunto: reducción >=1%, LI>0, >=4/5 años favorables, RAW supera PHASE_2006 puntualmente, Brier direccional condicional (p_UP/(p_UP+p_DOWN), solo realidad UP/DOWN determinada) no empeora vs LAST. Otros contrastes (RAW vs PHASE, RAW2006 vs RAW2016) y métricas por objetivo descriptivos, no tests confirmatorios. Emitir Brier, logloss, accuracy, recalls por clase, Brier/accuracy direccional condicional, cobertura, ambigüedad, resultados por objetivo, conteos train y predicciones por fase. Accuracy global no es criterio por desbalance. Mantener abstención o incertidumbre explícita en etapas posteriores; si no pasa, no adoptar este MLP ni inferir fallo de CNN/GAF. No retocar criterios según resultados. 

Código `research/R17_3_C1/entrenar_raw.py`, commit 13510fead89f3665e21eb12a04512e017acf1734, SHA256 `367a48b876c34ace4d5a47584f8aca15250254687a138db622cdae2db9ca4cf2`. 6/6 pruebas locales, incluyendo ejecución completa walk-forward sintética con faltantes y ambigüedad total, escalado no dependiente de futuro, Brier exacto, bootstrap reducción artificial y modelo. No se entrenó con el nuevo NPZ real en cloud. Por incidencia DNS del equipo, copia offline idéntica [entrenar_R17_3_C1.py](https://chatgpt.com/library?file_id=libfile_8826ffd059fc81918e41190515001328&account_id=personal). Usuario descarga a Downloads y usa Python WSL sklearn 1.8.0: verificar SHA de programa y archivo de entrada, --self-test, --input NPZ --out directorio nuevo --execute. Salida informe_R17_3_C1.json y predicciones_RAW_OOF.npz. Realizar validación de integridad y resultados luego de recibir consola/JSON.

Siguiente: protocolo distinto de CNN RAW/GASF/GADF sobre cohortes y controles equivalentes, considerar secuencias 5/10/15 sin tratar solapamiento como independencia. Integración de predicciones C122 sólo después de comparar imagen independiente, con predicciones genuinamente OOF y sin etiquetado C122. A4P provisional, retrospectivo 2020–24 reutilizado, no trading, ninguna validación prospectiva.
