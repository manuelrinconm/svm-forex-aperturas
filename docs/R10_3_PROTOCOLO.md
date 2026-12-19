# R10.3 — Protocolo de escala y reparto bilateral

19 diciembre 2026. Continúa [R10.2](R10_2_RESULTADOS.md). Pregunta: ¿se puede pronosticar el reparto de la amplitud, una vez fijada su escala? U=H−E, D=E−L, R=U+D. Fase completa disjunta, apertura propia de cada traslape. No modificar V3.1 ni R09.8 de adversidad; no confundir excursión contraria completa con adverso previo. 

Universo 11.237 elegibles 2016–24, misma validación anual expansiva 2020–24 (6449 fases). Escala idéntica para todos los candidatos conjuntos: P50(R) de HGB_C122 RAW R09-D1, pronósticos fuera de muestra ya emitidos por año; se elige RAW para mantener también 2020 (D2 calibrado comienza 2021). Nunca R realizado como escala de predicción; R realizado se usa solo para etiqueta de reparto S=U/R en entrenamiento, y diagnóstico después del cierre. S∈[0,1], no R=0 en el universo. 

Candidatos congelados:
- MITAD: S_pred=.5; equivalente a R50_MITAD R10.2.
- REPARTO_CAL: mediana ponderada por R de S en entrenamiento del mismo tipo y duración (menor valor acumulando al menos 50% de peso).
- REPARTO_C11, REPARTO_C122: HGB de cuantil .5 sobre S, sample_weight=R/mean(R) en entrenamiento. Mismos parámetros R10.2 (80 iteraciones, lr .06, hojas 15, min hoja 45, L2 2, early_stopping False, semilla 67). Sin optimización nueva. Peso por R enfoca el error de proporción en fases grandes, no garantiza minimizar exactamente MAE bilateral con escala pronosticada.
- Para todos, recortar S_pred a [0,1]; U_pred=R_pred*S_pred; D_pred=R_pred*(1−S_pred). Identidad suma y no negatividad verificadas.
- Comparadores de contexto (no comparten escala): R10.2 ATR_FIJO, ATR_MOVIL y HGB_C122 independiente, sin reentrenarlos. 

Métrica primaria: MAE conjunto de U,D (media de ambos errores en pips). Por lado, RMSE conjunto, MAE de suma, sesgo, MAE S y MAE S ponderado por R para candidatos coherentes. Resultados globales por fase/año. Contrastes emparejados REPARTO_CAL/C11/C122 vs MITAD, C122 vs REPARTO_CAL/C11, C122 vs HGB_C122 independiente y ATR_FIJO. Bootstrap circular de cuatro semanas por año (5000, semilla 67), IC nominal95%. Gate de cada candidato coherente respecto a MITAD: mejora de MAE conjunto con IC superior <0 y sin deterioro claro por lado (IC inferior >0). Posible mejora sobre referencia no implica habilidad direccional, que se medirá separadamente R10.4. Si ninguno cumple conservar MITAD como control de escala; sin ajuste post hoc. No evaluar 2025–26. No validación prospectiva.
