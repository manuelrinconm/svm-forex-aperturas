# R09-D2 — Protocolo de calibración temporal (previo a ejecución)

19 de diciembre de 2026. Continúa [R09-D1](R09_D1_DISTRIBUCION_AMPLITUD.md). Mantiene como objetivo R = máximo − mínimo de cada fase completa, con traslapes propios. No modifica V3.1, no evalúa lado ni adversidad. R09.8 de adversidad sigue pendiente.

Población: las predicciones fuera de muestra anuales ya generadas por D1. 2020 (1299 fases) inicia el historial de calibración; evaluación sobre las mismas 5150 fases de 2021–2024 para todos los candidatos. Sin etiquetas de 2025–2026. C11/C122 se conservan sin reentrenar. La referencia ATR_MOVIL permanece sin modificar. Los residuos son de predicciones originales de D1, no de correcciones previas. Cada fase puede ingresar al historial después de su cierre, nunca antes. El calendario y reloj conservan las limitaciones de D1.

Métodos fijados antes de ver resultados:

- RAW: cuantiles originales P10/25/50/75/90.
- Q_GLOBAL500: sumar al cuantil q el cuantil empírico q de (R − pred_q)/ATR de las últimas 500 fases cerradas, multiplicado por el ATR actual.
- Q_FASE252: igual, con las últimas 252 fases cerradas del mismo tipo (sin subdividir duración); mínimo 100, fallback global500. El agrupamiento y el tamaño de ventana cambian a la vez: no es una ablación aislada.
- CQR_GLOBAL500: referencia de intervalos, no un ajuste completo de la CDF. Para cada intervalo 50/80, score máximo(0, límite inferior−R, R−límite superior)/ATR. Corrección simétrica no negativa en pips con orden estadístico ceil((n+1)*(1−alpha)) de últimos 500; conserva P50. Solo puede ensanchar el intervalo original. Garantía conformal finita no asumida para series temporales dependientes. 
- Cuantiles corregidos no negativos y ordenados; CQR conserva centro y ensancha el intervalo exterior si hiciera falta para mantener anidamiento. No se seleccionan ventanas utilizando el resultado de evaluación.

Métricas: cobertura por cuantil (estricta y no estricta para empates), error absoluto medio de calibración de cinco cuantiles, cobertura/ancho/puntuación de intervalos centrales 50% y 80%, pinball medio y MAE P50. Desglose por año, fase, y tercil de ATR histórico definido antes de apertura con últimas 252 ATR de fase comparable por tipo (100 mínimo). Comparaciones de pérdidas contra RAW del mismo modelo mediante diferencias emparejadas, bootstrap circular 5000 réplicas de cuatro semanas por año. IC nominales, sin ajuste por búsquedas múltiples, condicionados a pronósticos existentes.

Criterio: buscar reducción de error de calibración junto con pinball e IS80 no deteriorados de manera clara; reportar tradeoffs en anchura, por año y grupos. CQR solo se interpreta como referencia de intervalos. No declarar victoria universal ni elegir método a partir de cobertura sola; si no hay mejora robusta, conservar RAW. 2021–2024 ya explorados, por lo que no se presenta como confirmación independiente.
