# L11.3 — Primera exploración no supervisada de V3

17 diciembre 2026. Continúa [piloto L11](L11_PILOTO_PREDICTIVO_V3.md) y [C03](C03_CIERRE_INTEGRADO_V3.md). Ensayo retrospectivo no confirmatorio; V3 congelada, reserva 2025–2026 cerrada. No predicción direccional ni rentabilidad.

## Método
Se verificaron todas las huellas del manifiesto del piloto L11; no se releyeron OHLC. 36 variables de ventanas 30/60/120 min, anticipaciones 30/60 min, soporte común 3574 sesiones evaluadas por anticipación 2020–2024. Ajuste anual expansivo. Ajuste no supervisado con X completas anteriores, incluso sin Q (3040–6074 filas a 30 min; 2904–5803 a 60 min). Asociación posterior usa sólo Q anteriores elegibles y finalizadas antes del corte inicial de prueba. Log1p de variables de escala, StandardScaler por plaza sólo en entrenamiento, recorte z ±5, PCA sin blanqueamiento >=80% de varianza. KMeans y GMM diagonal k=2/4/6, semillas 20261217 y +1; KMeans n_init=10, GMM n_init=3, reg_covar=1e-4, max_iter=300. Silhouette de hasta 1000 X de entrenamiento; ARI entre asignaciones de prueba de ambas semillas. No se usan etiquetas para ajustar agrupaciones ni elegir k. Asociación posterior por plaza: media Q de grupo con contracción 40 observaciones hacia media de plaza, o media residual Q-media20 con contracción hacia cero y suma a media20; GMM usa probabilidades. PCA+Ridge alpha40 residual es comparador supervisado. k4 contraste central, k2/6 sensibilidades. Alta Q>=q75 de entrenamiento por plaza. Bootstrap semanal pareado por año 1000 réplicas; IC nominales sin corrección múltiple.

## Hallazgos
PCA retiene 6 componentes a 30 min (80.11–80.48% varianza), 7 a 60 min (82.83–83.27%). PC1 fold 2024 a 30 min: escala/volatilidad 39.89%; PC2 eficiencia/conservación 13.96%. Silhouette mediana KMeans 2/4/6 .244/.173/.139; GMM .209/.148/.106. ARI medianas KMeans .997/.990/.912; GMM .985/.980/.520. Grupos parcialmente solapados; estabilidad por semilla no acredita regímenes persistentes.

| Modelo | MAE 30 | MAE 60 | AP 30 | AP 60 |
|---|---:|---:|---:|---:|
| Media20 |20.83251|20.83251|.35904|.35904|
| KMeans4 solo |21.37838|21.34500|.28252|.28633|
| GMM4 solo |21.45011|21.51146|.27270|.26258|
| KMeans4 residual |20.84676|20.84009|.35674|.35979|
| GMM4 residual |20.83160|20.84772|.35958|.35771|
| PCA+Ridge residual |20.84053|20.83773|.35989|.36178|

IC95% delta MAE de los tres ajustes residuales vs media20 cruzan cero en ambos cortes. PCA+Ridge a 60 min delta AP +.002740 [.000204,.005964] nominal, sin ajuste múltiple; no evidencia robusta. Agrupaciones solas inferiores a media20 en desempeño comparativo; k2/6 no aporta mejora material. Prevalencia alta .26413.

Selección por año/plaza del grupo de mayor residual estimado en entrenamiento: KMeans4 30 min 795 sesiones, alta 27.92% vs 25.98% restantes; residual +.47 vs -.11. KMeans6 30 min 420 sesiones, alta 31.19% vs 25.78%; residual -.11 vs +.04. GMM6 60 min 476 sesiones, alta 30.88% vs 25.73%, residual +1.89 vs -.27; sólo 13 seleccionadas en 2024 y ARI mediano .520. Hallazgo exploratorio, no grupo fijo ni señal validada. Predominio de escala en centroides de mejores grupos k6, con signo variable entre estratos.

12 controles superados: huellas, claves, dominio, lista X, cortes y fin histórico, completitud, purga, pesos normalizados, convergencia GMM, soporte/objetivos, predicciones acotadas, paridad media20 y etiquetas, permutar Q no cambia X ni preprocesamiento del último fold. No prueba universal de ausencia de fuga. Se mantienen exclusión retrospectiva de 258 lunes Tokio con Q y reloj provisional. No se probaron HDBSCAN/HMM/autoencoders ni perfilado inverso por alta Q.

## Custodia y siguiente paso
Paquete local L11_3_no_supervisado_2016_2024.zip SHA256 4f39278155ac6589fe0a077dff64c3cd2acf7e43b1de6ad8872aa3c5b13f33d9; contiene experimento.py, resumen_grupos.py, README, cargas PCA, centroides, asignaciones, predicciones, bootstrap, pruebas, versiones y SHA256SUMS. Insumos: carpeta L11_piloto con manifiesto y archivos listados. Ejecutar OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python experimento.py /ruta/L11_piloto; python resumen_grupos.py. Evidencias completas permanecen locales; no CI ni código productivo. No reoptimizar V3 ni abrir reserva.

Próximo paso: ampliar X multiescala (memoria, volatilidad y cambios de régimen, geometría de sesiones ya finalizadas, trayectorias parciales de sesiones solapadas estrictamente anteriores al corte) y perfilado contrastivo alta/baja V3 en entrenamiento, evaluación cronológica de selección inversa y señal incremental vs media20. No ajustar grupos con resultados de prueba. La validación confirmatoria queda pendiente.
