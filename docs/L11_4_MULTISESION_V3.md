# L11.4 — Memoria multisesión de V3
17 diciembre 2026. Continúa [L11.3](L11_3_NO_SUPERVISADO_V3.md). Ensayo retrospectivo exploratorio, V3 congelada, 2016–2024, sin reserva 2025–2026. No predicción de dirección ni rentabilidad.
 
## Método y controles
Tres manifiestos de L11 piloto, C03 y L10.3 verificados. Derivados de 7044 sesiones programadas, 6191 con Q. Entradas de sesiones con Q ya finalizadas a más tardar corte menos un minuto. Anticipaciones 30/60 min. Dos familias de memoria: misma plaza y últimas finalizadas de cualquier plaza. 17 descriptores geométricos, 3 indicadores de plaza, edad del cierre; 1/2/3/5 lags explícitos, 10/20/60 medias/desviaciones/pendientes, edades de extremos. Calendario. Secuencia3 combina ambas memorias de 3; multiescala añade misma plaza 10/60; híbrido añade ventanas 30/60/120 min, historia y sesión abierta observada sólo hasta corte. Disponibilidad/cobertura parcial con banderas, ceros sólo de descriptor cuando no disponible, no precios imputados. Se verificó paridad de cache con ventanas de 120 min del piloto, no releído histórico bruto ni certificado origen. Se exige 60 Q previas en todas familias; entrenamiento inicial común 2023 en vez de 2135, mismo test. Población ampliada sin requisito de ventanas cortas, 3839 por corte, incluye 258 lunes Tokio.
 
Walk-forward anual 2020–2024; 2019 validación inicial de selección cronológica expansiva según MAE previo. Escalado/recorte ±5 y PCA 80% ajustados en entrenamiento. Ridge alpha40 directo o sobre PCA, KMeans/GMM diagonal k4 sobre PCA con asociación posterior de residuo Q-media20 por plaza y contracción 40, SVR RBF C10 epsilon5 sobre PCA en familias principales. Q de sesión pasada puede ser X; la futura no entra en agrupación. Referencias Media3/10/20/60. MAE primario, AP/RMSE/rho secundarios. Alta Q según q75 de entrenamiento, mismo umbral del piloto para soporte común. Bootstrap pareado semanal 1000 réplicas estratificadas por año, plazas juntas, semilla 20261217. IC nominales sin ajuste por multiplicidad. No tratar anticipaciones como réplicas independientes. Reloj provisional.
 
## Resultados
66 configuraciones por corte (incluidas referencias y selector) en 3574 sesiones de soporte común, 43 en 3839 ampliado. 408 ajustes agrupamiento, 16/16 controles. 
| Configuración | MAE30 | AP30 | MAE60 | AP60 |
|---|---:|---:|---:|---:|
| Media20 |20.832506|.359038|20.832506|.359038|
| Ridge 3 sesiones misma plaza |20.703402|.365008|20.703411|.365002|
| PCA+Ridge geometría 20 misma plaza |20.668891|.385071|20.668889|.385065|
| PCA+Ridge híbrido |20.661239|.362442|20.635575|.365614|
| Selección anidada por MAE previo |20.850271|.370122|20.803753|.362881|
 
Geometría 20 misma plaza a 30 min: delta AP +.026033 IC95% [.007592,.043073], delta MAE -.163615 [-.317980,.005558]. AP superior a Media20 en cada año y cada plaza del soporte común. Híbrido 60 min delta MAE -.196931 [-.358409,-.034707]; delta AP +.006576 [-.011367,.026350]. Son mejores observaciones post hoc, no confirmación independiente. Selector cronológico no mejora robustamente MAE/AP (IC cruzan cero en ambos cortes). KMeans/GMM no aportan mejora consistente. Ampliado Media20 MAE20.751952/AP.353710; Ridge secuencia3+parcial 30 MAE20.640847/AP.361240; IC cruzan cero. Recuperados 265 casos, 258 lunes Tokio. No declarar aptitud operativa.
 
## Custodia y continuidad
Paquete local L11_4_multisesion_2016_2024.zip SHA256 f24d7cd85e8ed51edbde866e0c64f5110ac813ff9c656d743139e9f6d374a808. Incluye experimentos, bootstrap, predicciones, métricas, folds, selección, custodia lags, parciales, controles, versiones, manifiesto; no raw ni caches. Requiere carpetas previas L11_piloto, C03_cierre_integrado y L10_3_apertura con manifiestos y caches anuales creados por cache.py del piloto. Ejecutar OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python experimento.py /ruta/insumos y OPENBLAS_NUM_THREADS=1 python bootstrap.py. Evidencia completa local; no CI, no código productivo. Próximo: ablación de geometría 20 (comparar Q-only, escala, dominancia, conservación, trayectoria y orden), referencias dinámicas reforzadas, evaluar incrementalmente con selección anterior al test. No abrir reserva ni cambiar V3. HMM/HDBSCAN pendientes.
