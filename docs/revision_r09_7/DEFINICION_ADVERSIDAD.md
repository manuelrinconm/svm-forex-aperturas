# Definición vigente de adversidad desde la entrada

19 de diciembre de 2026. Aclaración del propietario y comprobación de continuidad científica del EUR/USD. Aplicable a los nuevos estudios de trayectoria y a la interpretación de V3.1. Se conservan los expedientes y fórmulas históricas.

## 1. Referencia y magnitud

El precio de referencia E es el precio de entrada, que en el estudio de sesiones es la apertura de cada fase completa. Tokio, Tokio–Londres, Londres, Londres–Nueva York y Nueva York se consideran fases disjuntas con sus propias aperturas y finales según el calendario C03. El reloj del proveedor conserva su condición provisional.

Sean U = máximo − E, D = E − mínimo, ambos en pips, y F = máximo(U,D). En la caracterización retrospectiva se orienta la trayectoria hacia el lado dominante s (alcista +1 si U>D, bajista −1 si D>U). Un empate no tiene lado dominante único.

En cualquier instante, la distancia adversa es

**a(t) = máximo(0, −s × (precio(t) − E)), en pips.**

El extremo adverso se mide siempre desde E. Se permite el descenso desde un pico alcista o el ascenso desde un valle bajista si el precio permanece del lado favorable. Tocar E equivale a adversidad cero. Solo cruzar E en contra del lado estudiado genera distancia adversa. Una vez fijada la entrada, esta no se desplaza al máximo o mínimo intermedio.

## 2. Orden y nota vigente V3.1

- A_pre es el máximo de a(t) hasta el primer alcance de F. A_post es el máximo de a(t) después de ese primer alcance y hasta el fin de la fase.
- Para expresar ambas magnitudes como proporciones se divide por F. El cálculo de F requiere el resultado completo de la fase. Es una etiqueta retrospectiva. En una predicción a la apertura, el lado dominante realizado, F y los valores adversos de esa fase nunca son predictores conocidos.
- Si se desconoce el orden de los extremos dentro de una misma vela M1, se conservan cotas inferior y superior. La decisión conservadora usa la cota superior y el caso indeterminado se conserva si las cotas cruzan el veto. El orden de velas diferentes sí se conoce. Conocer la apertura de la vela puede resolver algunos casos.
- W252 contiene 252 magnitudes de fases dominantes completas anteriores del mismo tipo y duración. M es su percentil histórico suavizado. Con las razones a_pre = A_pre/F y a_post = A_post/F, la nota es Q = M/(1 + a_pre + 0,25 × a_post), si el intervalo permite confirmar a_pre ≤ 0,20. Un adverso previo superior al 20 % veta la nota. El 10 % se conserva como referencia de calidad. La clasificación binaria posterior usa Q ≥ 60 puntos para buena.
- El adverso posterior penaliza de manera moderada solo cuando cruza la entrada. El retroceso favorable interno y el precio de cierre por sí solos no reducen Q. Esta aclaración no cambia la fórmula, el corte ni los resultados.
- En un diagnóstico de primer alcance de un objetivo T conocido al abrir (por ejemplo, P80 histórico), se distingue el evento de alcanzar T antes de exceder 0,20 × T en contra de E. Se mide hasta el primer alcance de T por el lado evaluado. El cruce posterior no cambia ese evento. Se trata de otro objetivo, con denominador T, no F. Examinar ambos lados no equivale a anticipar el lado dominante. En el estudio de rupturas, E es la apertura M1 posterior a la confirmación y el sentido es el de ruptura. 

Ejemplo para F alcista de 40 pips (simétrico para un movimiento bajista).

| Trayectoria en pips desde E | A_pre | A_post |
|---|---:|---:|
| 0, +30, +1, +40, +2 | 0 % | 0 % |
| 0, +30, 0, +40, 0 | 0 % | 0 % |
| 0, −4, +30, +1, +40, +2 | 10 % | 0 % |
| 0, +30, +1, +40, −8 | 0 % | 20 % |
| 0, −9, +30, +40, +2 | 22,5 %, veta | 0 % |

Las secuencias representan instantes de orden conocido. Retroceder de +30 a +1 o de +40 a +2 genera retroceso interno, con adversidad cero.

## 3. Compatibilidad de las investigaciones

| Etapa | Qué se verificó | Aplicabilidad |
|---|---|---|
| Primeros estudios de 30 minutos, V1/V2, L08–L10 y C01–C03 | La documentación histórica usa geometría, conservación y retrocesos desde extremos. L10.3 distingue pre_adv (cruce desde apertura) de post_dd (devolución desde pico); sus criterios Y añaden permanencia posterior. V3 de C03 incorpora K y T en Q. | **Antecedentes**. Existen mediciones de adverso compatibles, pero las calificaciones completas anteriores a V3.1 no equivalen al criterio actual. |
| L11.1–L11.6 | Los documentos de GitHub de los pilotos supervisados, no supervisados, multisesión y matriciales indican uso de V3 anterior congelada. | Comparaciones históricas de V3; para afirmar desempeño de sus métodos en V3.1 se deben usar etiquetas V3.1 y evaluar por separado. |
| V4 piloto y ampliación | candidates y metrics miden excursión previa desde un ancla fija en ambos sentidos. La nota y frontera eligen picos retrospectivos; el piloto tenía cotas más conservadoras antes de refinar el orden en la apertura de vela. | Definición de adversidad compatible. Las ventanas de 60/540 min y referencias agrupadas fueron antecedentes exploratorios. |
| V3.1 movimiento típico/objetivo primero | evaluate mide primer alcance y usa límite relativo a T fijado previamente. | Compatible para su propio evento. Sus horizontes históricos no sustituyen la fase completa. |
| V3.1 fases completas y penalización posterior | bounds y posterior usan E en ambas cotas. La calificación consolidada conserva M, veto previo, peso 0,25 posterior y alcance de F en la fase completa. | Compatible con la definición vigente. |
| XGBoost V3.1, Q60 y ocho características adicionales | extraer.py utiliza los estados y Q_valida consolidados. Etapa 1 separa F y M. Etapa 2 reconstruye A_pre/F y el veto por ticks a partir de aquellos estados. | Compatible, con separación entre magnitud, nota y adversidad. |
| R01 (sesiones, vela maestra y rango) | geometry usa entrada fija y acumulación máxima de excursión contraria, con cotas hasta T. | Compatible con la definición de adverso. Los eventos de ruptura y las ventanas comunes son otras poblaciones. |
| R02 y R03 | Pronostican máximo favorable y volatilidad tras ruptura. | No se evaluó adversidad como objetivo principal. Alcanzar cierta distancia no garantiza limpieza. |
| R04 | preparar.py obtiene a partir de E las distancias contrarias, conserva máximo previo hasta T y genera cotas de orden. pruebas_orden.py compara casos alcistas y bajistas. | Compatible para primer alcance tras ruptura; no usa drawdown interno. |
| R05–R08 y R09.1–R09.7 | Objetivo R = máximo − mínimo y su normalización por ATR anterior a la apertura. Los códigos tabulares y PhaseData de redes utilizan R_ATR. | Amplitud total, objetivo distinto. No se penaliza la adversidad ni se ha demostrado su predictibilidad por entrenar una red para R. |
| Auditoría R09.7 | labels reconstruye las cotas V3.1 desde los OHLC; first_hit usa E y el objetivo T histórico. Las regresiones para G y POST usan las etiquetas de cruce desde E. | Compatible. El AUC 0,518 para G mide el veto previo relativo a F, y el AUC 0,620 para ANY el primer alcance limpio de T por algún lado. |
| R09.8 y futuros estudios | Experimento de trayectoria pendiente; queda vigente esta referencia. | Separar el contraste de adversidad previa respecto al máximo dominante de la prueba de primer alcance de T. Mantener los dos eventos explícitos y no mezclar sus métricas. |

La auditoría de esta aclaración incluyó la documentación de las etapas anteriores publicada en GitHub, los archivos recuperados V4 y V3.1, expedientes L10.2–L10.5, R01–R08 y los códigos/resultados disponibles R09. No se reentrenaron modelos de las etapas históricas ni se reprodujeron por fila todos los pilotos de las primeras versiones. Los objetivos históricos incompatibles permanecen archivados, identificados como tales.

## 4. Verificación ejecutada

Se repitió el programa [auditar.py](evidencia/auditar.py) desde los insumos anteriores a 2025 para su análisis de etiquetas. La salida coincide con los [resultados publicados](evidencia/resultados.txt). Se verificaron 3.367.377 filas M1 originales (138 en cuarentena), 11.637 fases completas y 11.612 con lado dominante, 9.297 con referencia histórica suficiente, 2.141 buenas Q60. Las cotas reconstruidas de adversidad y las calificaciones coinciden con las archivadas. Se reproducen las cinco evaluaciones anuales 2020–2024 de magnitud y veto en el universo común de 6.185 fases.

Además, se ejecutaron seis grupos de controles sintéticos existentes de las funciones originales y siete escenarios compartidos (14 trayectorias al considerar ambos signos) en las funciones de V4, V3.1, R01, el control original de orden R04 y la auditoría. Dos controles adicionales separan orden intraminuto y extremo final de primer objetivo. Todos pasaron. Los hashes de las funciones revisadas constan en [pruebas_adversidad.txt](evidencia/pruebas_adversidad.txt).

Para repetir las pruebas sintéticas de esta aclaración, colocar una copia única de cada ZIP requerido por [verificar_adversidad.py](evidencia/verificar_adversidad.py) bajo el directorio de insumos. Las pruebas extraen solo las funciones explícitamente seleccionadas de los scripts previamente revisados, sin ejecutar sus rutinas de lectura o entrenamiento. Se requiere NumPy.

```bash
python evidencia/verificar_adversidad.py /ruta/insumos evidencia/auditar.py
```

Para repetir la auditoría histórica completa, seguir [EVIDENCIA.md](EVIDENCIA.md). La lectura del paquete de tensores mixto de R09 conserva la limitación descrita allí (recorte analítico al prefijo histórico). Esta aclaración no ejecuta otra evaluación de 2025–2026.

**Conclusión:** el cálculo vigente de trayectoria cumple el criterio de entrada fija y excursión contraria. La discrepancia pertenece a las fórmulas anteriores. No se identificó una confusión con retrocesos internos en la implementación de V3.1 ni en los contrastes recientes de adversidad revisados. Las limitaciones predictivas documentadas no se explican por haber penalizado los retrocesos internos.
