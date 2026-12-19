# R11.5 — Resultados de referencia
19 diciembre 2026. Protocolo previo 68053a6b42b962dafcd51bd89e48be8c24e76373. 3850 fases 2022–24; 2021 arranque. Paridad W252 con R11.4 y prefijo causal PASS. Ningún ajuste de modelo. ANY seguro, tolerancia 20%, TOP20, cuatro objetivos. 2025–26 excluidos.
|FACT_SIM|Cobertura|EA|Precisión|Lift macro|Recall|
|---|---:|---:|---:|---:|---:|
|W252|.244351|.166737|.285217|1.424729|.346403|
|W63|.216169|.046419|.277070|1.319139|.285448|
|W21|.247662|.047881|.265975|1.266090|.313425|
|ADAPT63|.202338|.012007|.269024|1.254146|.253717|
Base .221299. EA = promedio error absoluto de cobertura año-objetivo vs .20; no error del modelo de probabilidad.
|Método|Delta EA vs W252, IC98.33|Delta precisión vs W252, IC98.33|Delta precisión vs todas, IC98.33|Gate|
|---|---|---|---|---|
|W63|-.120318 [-.182610,-.059349]|-.008147 [-.030315,.018098]|+.055771 [.030598,.083138]|FAIL|
|W21|-.118856 [-.193738,-.056542]|-.019243 [-.042912,.004795]|+.044676 [.024713,.065817]|FAIL|
|ADAPT63|-.154730 [-.225542,-.070215]|-.016193 [-.044276,.011002]|+.047726 [.024290,.072002]|FAIL|
Todos mejoran estabilidad y enriquecen vs todas; no demuestran no inferioridad de precisión con margen -.02. No afirmar deterioro significativo (IC incluye cero). Reducción EA 72.16%, 71.28%, 92.80%. ADAPT63 controla tasa, no probabilidad de éxito.
|FACT_SIM cobertura|2022|2023|2024|
|---|---:|---:|---:|
|W252|49.68%|2.61%|21.71%|
|W63|25.04%|15.50%|24.39%|
|W21|27.11%|22.79%|24.46%|
|ADAPT63|18.70%|22.12%|19.85%|
Rango cobertura trimestral W252 0.23–70.62%, ADAPT63 10.94–27.15%. FACT_SIM 40 pips W252 precisión 17.37%, W63 13.95%, W21 13.64%, ADAPT63 12.74% (base 9.48%); enriquecimiento descriptivo. R11.5 no identifica dirección. HGB_C11 ADAPT63 EA .005144, precisión .256567; C122 EA .004985, precisión .262051; secundarios sin gate. 
Decisión: no adoptar cambios de selección; conservar FACT_SIM W252 como referencia comparativa, no como regla operativa. Cerrar exploración de frecuencia salvo nueva hipótesis. Congelar candidatos R09-D2, R10.6 RAW, R11.3 FIX C11 para eventual evaluación independiente de probabilidades y selección, sin recalibrar usando el test. Datos 2025–26 ya vistos parcialmente por líneas anteriores: no afirmar holdout virgen; requiere protocolo y autorización separada o datos prospectivos genuinamente inéditos. No simulación económica, ni criterio de operación. 
Script adaptar_seleccion.py SHA256 798e181783564cd869eb16740b65c9d1067326a73f03ce03d208d0a0a0d6b464. Requiere evaluar_seleccion.py y archivos R11.2/3/4. Salidas resultados_R11_5 (resumen, estratos anuales/trimestrales/por fase/objetivo, bootstrap, selecciones, config). Réplica Ubuntu pendiente.

## Réplica Ubuntu — 19 diciembre 2026
3850 fases; paridad W252/prefijo causal PASS. FACT_SIM W252 cobertura .243117, precisión .284350, EA .167288; W63 .214221/.280232/.045510; W21 .246299/.268992/.046556; ADAPT63 .202078/.269297/.012246. EA reducción 72.795%, 72.170%, 92.680%. Delta precisión W63 -.004118 IC98.33 [-.025706,.021941]; W21 -.015359 [-.041665,.009988]; ADAPT63 -.015054 [-.043593,.012682]. Ni uno pasó margen -.02, todos enriquecen vs todas. Gate FAIL confirmado. No demostrar deterioro significativo. W252 permanece referencia, no regla operativa. Cierre R11.5. R12.0 congelación antes de cualquier evaluación externa, 2025–26 no evaluados en esta cadena.
