# R16.1 — Asimetría del futuro frente a extremos observados
20-12-2026. Protocolo cda29d1a53daa9126c422bcd04ef6498aad3733e; código 56ed67f78710d53f9a20930c35385c54ec7b4842. Ejecución de referencia sobre caché normalizada certificada 2016–24; réplica Ubuntu completada el 20-12-2026. 11.237 fases elegibles totales. Pruebas sintéticas, prefijo de muestra, continuidad de cada fase, paridad de rango y medias R14.1 5/15/30 PASS. Se corrigió cálculo de extremos/asimetría a ticks enteros para evitar falsos empates o nuevas extensiones por redondeo, y se amplió prueba de paridad a 30 min. Sin ajuste de hipótesis, señales, ventanas, parámetros, criterios o selección.
 
| Min | n 2020–24 | F_U media | F_D media | E_U media | E_D media | R conocida / R total (media de cocientes) | Mediana abs A_F | Mediana abs A_E |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|0|6449|16.12|16.02|16.12|16.02|0%|0.5741|0.5741|
|5|6449|15.73|15.81|13.37|13.35|20.13%|0.5705|0.7254|
|15|6449|15.21|15.43|11.64|11.74|32.16%|0.5719|0.8673|
|30|6449|14.56|14.64|9.95|10.06|43.33%|0.5770|1.0000|
|60|5917|13.74|13.76|7.69|7.75|56.84%|0.5725|1.0000|

F desde cierre observado, E ampliaciones de extremos de fase, sin nueva entrada ni cambio de adversidad. A_F fuerte aunque signo agregado casi equilibrado. Mediana |A_E|=1 en 30/60 entre casos definidos significa a menudo un solo extremo se amplía; no es acierto de predicción ni implica F unidireccional. Cohorte 60 distinta (duración>60). A_T a 5/15/30 permanece exactamente igual al 0 porque son las mismas etiquetas realizadas de fase completa.

1/24 contrastes preespecificados pasa: posición del cierre dentro del rango a 15 min, n=6439 sin empates F; persistencia 47.9888%, reversión 52.0112% (abstención 0.5), IC simultáneo reversión [50.0143%,53.9097%], 5/5 años signo favorable 2020–24. Marginalmente supera umbral práctico de 2 pp y estadístico; no interpretar exactitud como probabilidad individual calibrada. Spearman posición vs A_F +0.00765 en 2016–19, -0.03415 en 2020–24; señal no estable en periodos completos del histórico, decrece en años recientes. En 15 min posición alta positiva/negativa, F_U/F_D medias 14.85/15.48 y 16.02/15.22; no extrapolar un efecto causal. 23/24 restantes no pasan. Correlación posición con A_T a 15 min ≈0.382, con A_E ≈0.289, con A_F ≈-0.034: separar geometría conocida y alcance posterior. No adoptar regla direccional, no seleccionar sólo la ventana más favorable retrospectivamente. R16.2: ponderación simétrica/reflejada de escenarios históricos según coincidencia de prefijo normalizado, con contracción hacia referencia uniforme y comparación por h con R14.1 HIST_R50, incluyendo pruebas de señal asimétrica sobre F. Sin 2025–26. No hay backtest económico.

Réplica Ubuntu: SHA normalizado anual 2016–24 PASS, sintéticas, prefijo, continuidad y paridad R14.1 PASS. Tablas y 24 contrastes reproducidos a precisión impresa, 1/24 PASS (posición a 15 min). Sin entrenamiento. Cierre técnico confirmado; hipótesis exploratoria pendiente de comprobar en R16.2 y datos nuevos.
