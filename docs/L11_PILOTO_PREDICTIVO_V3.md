# L11.1–L11.2 — Piloto predictivo retrospectivo V3

> **Nota de continuidad · 19 de diciembre de 2026.** Este expediente corresponde a V3 histórica. Su nota incluye conservación y retrocesos internos. La definición vigente V3.1 mide únicamente la excursión contraria a la entrada. Ver [aclaración de adversidad y compatibilidad](revision_r09_7/DEFINICION_ADVERSIDAD.md). Se mantienen las fórmulas y métricas de este expediente como antecedente.

17 diciembre 2026. Continúa [C03](C03_CIERRE_INTEGRADO_V3.md). Ejecución local exploratoria, no confirmatoria; no abre reserva 2025–2026. No cambia V3, ni habilita operaciones. C03 oficial e incertidumbre temporal externa continúan pendientes.

## Protocolo y población

- Objetivo Q continuo 0–100 de sesión completa (540 min); 2016–2024. No predecir signo ni rentabilidad.
- Anticipaciones 30 y 60 min antes de apertura. Último cierre admisible un minuto antes del corte. Ventanas estrictas de 30/60/120 barras; no imputación. 12 indicadores por ventana: rango, excursión máxima, desplazamiento neto absoluto, balance, eficiencia, RMS, amplitud media, salto máximo, fracción de incrementos cero, bilateralidad de cierres, alternancia, conservación absoluta. Más media, desviación y última Q de 20 sesiones previas finalizadas de misma plaza, calendario (plaza, día y mes cíclico). No usar propiedades de sesión futura como entradas.
- 3.367.377 registros leídos mediante lector candidato C03 con 138 en cuarentena; 7044 claves por anticipación, 6191 Q, 5709 soporte común, 3574 evaluadas por anticipación en 2020–2024. Entrenamiento inicial 2135; expansión anual. Purga por fecha final de etiqueta antes del primer corte de prueba, escalado únicamente con entrenamiento. Historia dinámica disponible al corte, incluso dentro de año de prueba, sin reentrenar dentro del año. Elegibilidad retrospectiva condicionada a disponibilidad de Q; no es una señal observable en tiempo real.
- 10 controles superados: claves únicas, dominio, anticipación, historia previa, etiquetas iguales, soporte común, completitud, modificación de futuro sintético, hueco sin imputación, reflexión.
- Importante: 258 lunes Tokio con Q en 2020–2024 excluidos por cobertura de ventanas; cero lunes Tokio en soporte común. No extrapolar a esa población.
- Modelos fijos (sin búsqueda): Ridge alpha=10; SVR RBF C=10 epsilon=5 gamma=scale; HistGradientBoosting 100 iteraciones, 15 hojas, learning_rate=.05, l2_regularization=10, min_samples_leaf=30. Referencias: mediana plaza del entrenamiento y media últimas 20 Q. Predicciones limitadas [0,100].
- Primario MAE, secundario RMSE, Spearman, AP de ordenar Q >= cuantil .75 por plaza fijado sólo con entrenamiento. Prevalencia .26413; AP no es calibración. 1000 réplicas semanales estratificadas por año con plazas juntas, pareadas, intervalos exploratorios sin corrección múltiple. Contraste contra media20 es post hoc.

## Resultados (soporte común)

| Modelo | MAE 30 min | MAE 60 min | AP 30 min | AP 60 min |
|---|---:|---:|---:|---:|
| Mediana plaza |21.6723|21.6723|.2314|.2314|
| Media20 |20.8325|20.8325|.3590|.3590|
| Ridge historial |20.9253|20.9253|.3440|.3440|
| Ridge mercado |21.1609|21.2438|.3267|.3199|
| Ridge integral |20.8679|20.9165|.3534|.3516|
| SVR |21.2388|21.2593|.3322|.3246|
| HGB |20.9574|20.9983|.3470|.3364|

MAE diferencia contra mediana para media20: -.8398, IC95% [-1.2081,-.5158] (30 min). Contra media20: Ridge integral +.0354 [-.1598,.2257] a 30 min y +.0840 [-.0959,.2698] a 60 min; SVR +.4063 [.1388,.6702] y +.4268 [.1552,.7021]. No se acredita mejora MAE de modelos sobre media20; SVR peor en el piloto. Media20 rho .2189, AP .3590 vs prevalencia .2641. Señal modesta, no aptitud operacional. RMSE Ridge integral 24.5023 frente a media20 24.6691 a 30 min. No hay superioridad universal de media20. Selección de modelos aún no congelada.

## Custodia, reproducción y continuidad

Paquete local entregado: L11_piloto_predictivo_2016_2024.zip, SHA256 f4f79fde1eabb23f9b24b00e532c1120a31e75b6dd728bf22abc5a95cb41c29e. Incluye protocolo, scripts cache.py/piloto.py/contraste_media20.py, variables y predicciones, métricas globales/anuales/por plaza, bootstrap, cobertura, folds, pruebas, recibos y versiones, SHA256SUMS. No incluye raw ni caches. Primera ejecución superó límite; se rehízo en bloques de años. Requiere archivos anuales segregados y C03_cierre_integrado en /mnt/data; instrucciones en README del paquete. Resultados no ejecutados por CI de GitHub; evidencia completa permanece local. No se modifica código productivo.

Siguiente: L11.3 investigación de señales previas complementarias (regímenes de volatilidad, tendencias de varios días, geometría anterior por plaza y sesión ya finalizada, estacionalidad); comparar incrementalmente con media20 y referencias dinámicas más fuertes, con selección anidada y evaluación cronológica. Evaluar por separado lunes Tokio sin imputar datos. No reoptimizar Q ni abrir reserva sin autorización específica. La validación confirmatoria temporal permanece pendiente. No inferir rentabilidad.
