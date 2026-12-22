# R17.3-C4B cierre y R17.3-D0 diagnóstico C122 + GAF (22-12-2026)

## C4B completado: NO_PASS

Fuente [consola WSL](https://chatgpt.com/library?file_id=libfile_aaa5373506ec8191b43fb32ed9f5babe&account_id=personal), SHA copia recibida `ae0031ec4a360f2a3a84f25f1da5df01bdbd88d56ce99edc39d5b0a09147ff2b`; SHA script OK, 5/5 pruebas WSL (incluye Torch), 20 ajustes anuales, 6449 fases comunes, 6164 con secuencia, 3203 fases válidas, 5632 filas dirección válida, 25769 determinadas. [Protocolo C4B](R17_3_C4B_PROTOCOLO_GRU_SECUENCIAS.md). Informe y predicciones en `/mnt/c/Estrategia SVM Quant/Datos/R17_3_C4B_20261222_005618`, predicciones_secuencias_OOF.npz SHA `753f2d36ccb379877ee0b32d6790d5fe47ca6e22191d0b03175c22f54bd2915e`. Consola recibida; archivos completos permanecen en WSL.

| Modelo | Brier dirección por fase | Acierto condicional por fila | Brier global por fase |
|---|---:|---:|---:|
| Moneda justa | .250000 | 50% esperado | n/a |
| CNN_RAW | .254077 | 50.8168% | .345062 |
| CNN_GAF | .253541 | 49.6094% | .344564 |
| SEQ1 | .270451 | 49.8224% | .349003 |
| SEQ5 | .271634 | 49.3963% | .350447 |
| SEQ10 | .270000 | 50.7102% | .349913 |
| SEQ15 | .268365 | 50.7280% | .349547 |

Primario SEQ15 vs referencia 0.25: reducción −7.345823% IC95% [−9.290604%,−5.479033%], 0/5 años favorables: −8.228%,−5.759%,−9.446%,−5.367%,−7.662%. Vs SEQ1 +0.771568% (IC [−.779579%,2.304359%]), descriptivo; Brier global vs LAST15_C1 −1.155477%. 1/5 gates (únicamente supera SEQ1 puntualmente). No adoptar. **Cerrar familia de imágenes preapertura independientes, RAW/MLP, CNN RAW, GAF y secuencias probadas**. No implica imposibilidad de predecir en todos los contextos, ni habilita retoques para rescatar resultados. 

## D0: hipótesis distinta, combinación causal sin reentrenamiento

Manuel indicó continuar. Completar idea previa de C122 como filtro de amplitud y modelo de imágenes como dirección. ¿Existe habilidad direccional de GAF previamente congelado *condicionada a amplitud pronosticada*, aunque no se demostrara sobre universo completo? No entrenar ni alterar modelos, ni elegir umbrales por desenlace. Fijar una sola regla simple y transparente, no optimizada: para objetivo X en 10/20/30/40 pips, seleccionar si **P50_C122_2006 de rango total >= X**. P50 es mediana pronosticada de high-low, no probabilidad de alcance limpio desde apertura. C122 forma filtros, no provee etiquetas ni asegura movimiento válido. Modelo direccional CNN_GAF fijado por idea original de coordenadas polares, no por ranking de resultados. Comparadores congelados LAST_FACT y PHASE_C1. No añadir HIST_TRAY. Incluye todas las fases seleccionadas, incluso imagen faltante con fallback de C3, sin selección por etiqueta futura. 

Entradas: C122_dataset.npz SHA afdd0ba68cd5ae25b25b2d52278f658c5065a1dc3360af4cc09c6210f20b32f2 en `/mnt/c/Estrategia SVM Quant/Datos/R17_C122_20261221_235222/dataset`; predicciones_OOF.csv.gz en `/mnt/c/Estrategia SVM Quant/Datos/R17_C122_20261221_235222/resultados`; predicciones_GAF_OOF.npz SHA c03327db17e5097e0c50c3918d4c1703e4947e941f22d966a808cfd4cf1d4423 en `/mnt/c/Estrategia SVM Quant/Datos/R17_3_C3_20261222_003936`. Verificar 6449 claves start/end únicas, año, fase, goals, Y, fechas 2020–24, cuantiles finitos ordenados en cada uno de tres modelos de CSV; reproducir tres pinball reportadas exactamente a tolerancia 1e-9 contra R de dataset C122, registrar SHA del CSV (no se había publicado hash del CSV). Verificar probabilidades GAF. Esto no reemplaza auditoría independiente upstream de OOF, que permanece retrospectivo.

Primario: Brier dirección condicional en metas seleccionadas que en realidad son UP/DOWN, promedio de metas válidas seleccionadas por fase (evitar duplicación de pesos), vs moneda justa .25. Reportar número de fases válidas por año (si alguna <100, INCONCLUSIVE_COVERAGE); bootstrap pareado de 4 semanas por año 10000 réplicas, seed173. Gate preespecificado: >=1% reducción relativa, LI95>0, 4/5 años positivos, superar LAST_FACT y PHASE_C1 puntualmente, cobertura mínima antes señalada. Descriptivas tasas de validez por objetivo en seleccionado/rechazado/todos y seleccionado con imagen, acierto direccional condicional, conteos ambas direcciones/ninguno/ambig. Como diagnóstico de uso conjunto, para cada objetivo registrar porcentaje de seleccionados determinados que efectivamente alcanzan limpio la dirección argmax p_UP|válido (incluye todos los NONE como no acierto). No simular trading ni multiplicar probabilidades como independientes; geometría BID sin costos. Todos los objetivos permanecen; no seleccionar subgrupo con mejor resultado a posteriori. Aunque pase, no adoptar sin validación genuinamente futura, 2020–24 repetidamente examinados. Si falla, no retocar filtro o modelo: discutir información nueva después de apertura o replantear objetivo.

Código `research/R17_3_D0/evaluar_combinacion.py` commit 5423015ac34126f660ea6d955fd59815375b5a2b, SHA `1d1c404dede72809f3c2e1de5db9a8dc135d110b1289556b082685f259a0aae9`. [Offline evaluar_R17_3_D0.py](https://chatgpt.com/library?file_id=libfile_656a457edbb081919340e347f9fee858&account_id=personal). Importa entrenar_R17_3_C2.py original en Downloads (SHA verificado). 3/3 tests locales lógicos sintéticos; ejecución real pendiente. Python r14 numpy, no torch ni red necesarios. --dataset C122 NPZ --forecasts CSV.gz --gaf C3 NPZ --out nuevo --execute. Salida informe_R17_3_D0.json. Mantener A4P provisional, 2025–26 excluido, HIST_TRAY pausado, sin trading.


## Resultado real D0 — 22-12-2026

Fuente: salida de Ubuntu enviada por Manuel en conversación; no se ha leído el JSON original del disco ni certificado su contenido independientemente. SHA script OK y 3/3 self-tests. Informe local: `/mnt/c/Estrategia SVM Quant/Datos/R17_3_D0_20261222_154948/informe_R17_3_D0.json`. SHA del dataset C122, GAF y script coinciden con protocolo; SHA CSV previsiones verificado por las paridades del script y reportado: 638ed73e8cc978893a8134185ffea26d7e926ad2d037815efe3a4a18c837f279. holdout_accessed=false. 6449 fases, 6432 seleccionadas, 14414 fase-objetivo seleccionadas, 3017 fases con dirección válida, 4622 filas válidas; por año 630/582/673/598/534. 

**NO_PASS: 1/6 gates (solo cobertura).** Brier por fase PHASE_C1 .2518857267911238, LAST_FACT .25247165204698463, CNN_GAF .2530072769762725, moneda .25. Acierto condicional por fila 51.4063%, 51.1683%, 50.5409% respectivamente. Reducción relativa GAF vs moneda −1.2029107905090042%, IC95% [−2.0479151449648687%, −.3674922750569394%], 0/5 años favorables (−1.22717%, −2.17480%, −2.12915%, −.06576%, −.22114%). Vs LAST_FACT −.2121525%, IC [−.5705078%, .1420370%]; vs PHASE_C1 −.4452615%, IC [−1.0061858%, .1034275%]. No modificar a posteriori ni adoptar combinación C122+GAF.

### Evidencia descriptiva de enriquecimiento por C122

Tasas de eventos UP/DOWN entre casos determinados (excluye AMBIGUOUS), respecto del objetivo y adversidad original <=20%. C122 pronostica rango high-low, no garantiza alcance limpio. El filtro fue P50 >= X. 

| X pips | Seleccionadas | Determinadas sel | Válidas sel | % válidas todas | % válidas seleccionadas | % válidas rechazadas | Aciertos dirección elegida / determinadas sel |
|---:|---:|---:|---:|---:|---:|---:|---:|
|10|6432|6420|2299|35.7931|35.8100|29.4118|1166/6420 =18.16%|
|20|4825|4816|1490|26.8012|30.9385|14.5320|753/4816 =15.64%|
|30|2291|2287|617|15.8597|26.9786|9.7426|302/2287 =13.21%|
|40|866|866|216|8.9950|24.9423|6.5210|115/866 =13.28%|

En 40 pips tasa seleccionada/todas 2.77×, conservando 216 de 580 válidas (37.24%) al seleccionar 866/6449 (13.43%) fases. Selección 10 pips prácticamente universal. No se probó formalmente el enriquecimiento como endpoint primario, no elegir el mejor objetivo ex post ni interpretar aciertos como rentabilidad. Estos resultados respaldan descriptivamente el rol C122, no establecen una estrategia; faltan dirección robusta, confirmación independiente y evaluación de ejecución/costos.

### Cierre y siguiente decisión

Cerrar familia de imágenes preapertura examinada (RAW/MLP, CNN RAW, GAF, GRU secuencias, combinación D0). No ajustar ventanas, arquitecturas ni umbrales retrospectivamente. Conservar C122 congelado. HIST_TRAY sigue pausado por instrucción de Manuel. Hipótesis nueva propuesta, pendiente de acordar: usar información de velas M1 ya cerradas tras la apertura (5/15/30 min, inicialmente 5/15), con C122 como filtro preapertura, y evaluar dirección y probabilidad de alcanzar objetivo restante bajo restricción adversa original. Excluir por regla observable a la hora de decisión objetivos ya alcanzados, invalidados o ambiguos; reportar cobertura y comparaciones comunes con baseline geométrico (distancia restante y adversidad ya observada) y referencias históricas R14.3/R16 congeladas, sin afirmar novedad respecto a ellos hasta cotejar protocolos. No confundir anticipación preapertura con confirmación posterior ni acierto condicionado a futuro. Mantener evaluación desde apertura y definir separadamente cualquier futuro precio de decisión; no llamar backtest de trading. Antes de implementar, fijar protocolo, auditar periodos 2025–26 (CSV existen, panel A4P únicamente 2006–24, tz provisional y verificar exposición histórica), evitar reutilizar indefinidamente 2020–24. No usar HIST_TRAY, no resultados prospectivos, no trading. No hay nuevo script ni entrenamiento autorizado todavía.
