# R10.6 — Resultados de referencia
19 diciembre 2026. Protocolo previo commit 00f98edc72daac5bab7e24dcedb08dc73bbd5fb4. Paridad R10.5 U,D,R y prueba de prefijo (alterar etiquetas desde inicio 2022) PASS. 2020 arranque OOF; 5150 emisiones 2021–24 evaluadas. 2025–26 excluidos. Réplica Ubuntu completada; decisión final en adenda.
| Modelo | Pinball | Cobertura 80 marginal | Cobertura simultánea | Ancho 80 | IS80 | Cobertura 50 marginal | Brier marginal | Brier conjunto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ATR_MOVIL | 3.4808 | .7918 | .6577 | 30.6077 | 45.6539 | .4936 | .1420 | .0881 |
| RAW | 3.4348 | .7967 | .6625 | 30.0551 | 44.8427 | .4959 | .1402 | .0858 |
| PAIR252 | 3.4307 | .7977 | .6649 | 30.3898 | 44.8019 | .5000 | .1400 | .0854 |
Cobertura simultánea de dos intervalos marginales 80% no tiene objetivo 80%.
Delta PAIR252 vs RAW: pinball -.00409 [-.00795,-.00026]; Brier marginal -.00023 [-.00043,-.00003]; conjunto -.00035 [-.00065,-.00006]. Gate local ADOPTAR=True (revocado tras réplica), mejora modesta ~0.12%, IC nominal sin corrección por multiplicidad; provisional, no validación prospectiva. 20/5150 fallback por historia <30. PAIR252 vs RAW por régimen alto 4.5316 vs 4.5316, bajo 2.9051 vs 2.9179, medio 3.1859 vs 3.1824. Coberturas PAIR252 79.88%,78.64%,81.10% respectivamente; n 1377,2109,1664. Por fase (TK,TK+LD,LD,LD+NY,NY) cobertura .8067,.7913,.8015,.7977,.7913. No mejora uniforme: 2021 ligeramente peor, fase LD y régimen medio peor en pinball. 
| Umbral pips | P(U>=t)=P(D>=t) media | U observado | D observado | Ambos pred | Ambos obs | Cualquiera pred | Cualquiera obs |
|---|---:|---:|---:|---:|---:|---:|---:|
|10|.5504|.5555|.5435|.2094|.2095|.8913|.8895|
|20|.2700|.2680|.2750|.0382|.0379|.5018|.5050|
|30|.1314|.1295|.1307|.0093|.0083|.2535|.2518|
|40|.0694|.0643|.0682|.0030|.0027|.1357|.1297|
Estas son probabilidades medias, varían por apertura. La proximidad promedio no garantiza calibración condicional para todos los estratos. Eventos raros, en ambos sentidos >=40 solo 14 observaciones. No inferir orden ni adversidad temporal de extremos. La simetría es elección de diseño por ausencia de evidencia direccional útil. El candidato PAIR252 mantiene pares conjuntos y no suma cuantiles marginales. R09-D2 amplitud sigue separado; no cambiar V3.1. Siguiente: réplica y laboratorio R11 (R09.8 pendiente de adversidad incremental) con etiqueta adversa exclusivamente cruce de apertura en contra antes del objetivo, M1 y ambigüedad intrabar explícita. 
Script calibrar_bilateral.py SHA256 d4a6a4c0b1348ba1257cee4ef21b3ea1aca7ec855cb6b13978d2fd139790fc7e. Entradas muestras, R10.1, R09-D1, R10.5. Salidas resultados_R10_6: predicciones, resumen, anual, fases, regimen, fase_regimen, eventos, fiabilidad por decil, bootstrap, config. El prefijo comprueba causalidad del calibrador, no reentrena D1.

## Adenda definitiva — réplica Ubuntu
Paridad y prefijo PASS; 5150 fases. PAIR252 pinball 3.4307 vs RAW 3.4337, cobertura .7980 vs .7965. Delta pinball -.00291 [-.00665,.00086]; Brier marginal -.00018 [-.00037,.00000]; conjunto -.00027 [-.00055,.00001]. Gate ADOPTAR=False. No reproducida mejora incremental robusta, conservar SIM_R50 RAW; PAIR252 no adoptado. RAW vs ATR_MOVIL pinball -.04714 [-.05937,-.03582], Brier marginal -.00187 [-.00239,-.00137], conjunto -.00235 [-.00284,-.00188]. Reproduce apoyo a RAW. Diferencias numéricas de D1/entorno, no identidad bit a bit. No seleccionar un resultado favorable de dos. Próximo R11.1 con M1 histórico, sin cambios V3.1.
