# R10.1 — Caracterización de las excursiones bilaterales desde apertura

19 de diciembre de 2026. Continúa el cierre exploratorio de amplitud total [R09-D3](R09_D3_RESULTADOS.md). No se modifica V3.1 ni se sustituye R09.8 de adversidad. Reloj EET/Helsinki provisional como en la reconstrucción certificada C03; no se evalúan etiquetas 2025–26. No es un entrenamiento ni una predicción.

## Etiquetas y custodia

Para toda fase disjunta completa (TK, TK+LD, LD, LD+NY, NY), E es la apertura, H el máximo, L el mínimo. U=H−E, D=E−L, ambas en pips no negativos. R=U+D=H−L. F=max(U,D) y G=min(U,D). F/R se conoce retrospectivamente; no usarlo como característica contemporánea. D es la excursión bajista, no necesariamente el adverso previo al alcanzar un objetivo alcista; el orden requiere M1 (y cotas si ambos extremos ocurren en una misma vela). El lado que hizo F no se conoce en la apertura.

Se reconstruyeron los extremos del precio relativo de todas las velas M15 de cada fase (ancla de primera apertura, no de cada vela), desde el tensor inmutable R09.1. Cuantización a décimas de pip; comprobación de hashes M15_fases.npz, fases.csv, muestras.csv, contexto.npz, OHLC y cronología sin solapamiento ni velas faltantes. Las 11.637 fases completas 2016–24 coinciden con R06 histórico auditado en M1 para U,D,R y desplazamiento final, sin discrepancias. 11.237 tienen predictor ATR y contexto causal elegible; 400 se mantienen en descripción, no en futuras comparaciones con predictores. No se utiliza la fase objetivo como entrada del modelo. Se verificó correspondencia de identidades de C122 y muestras, y fin de última fase previa <= apertura objetivo. El conjunto 2025–26 mezclado en el tensor se excluyó de todos los cálculos de etiquetas/estadísticas.

## Resultados descriptivos

| Variable (pips) | Media | P10 | P25 | P50 | P75 | P90 |
|---|---:|---:|---:|---:|---:|---:|
| U | 16.24 | 2.0 | 5.3 | 11.7 | 21.8 | 35.0 |
| D | 15.85 | 1.8 | 5.0 | 11.3 | 21.5 | 34.3 |
| R | 32.09 | 14.2 | 19.2 | 26.9 | 38.5 | 55.5 |
| F | 25.32 | 9.9 | 13.9 | 20.6 | 31.0 | 45.4 |
| G | 6.77 | .8 | 2.4 | 5.2 | 9.2 | 14.1 |

Universo = 11.637 fases completas. Mediana del máximo favorable retrospectivo 20.6 pips; mediana del otro lado 5.2 pips. No son una pareja de valores de una misma fase; sumar medianas o cuantiles marginales no equivale al cuantil de R.

| Fase | n | Mediana U | Mediana D | P90 U | P90 D | Mediana R | Dominante alza | Dominante baja | Empate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TK | 2333 | 11.30 | 11.50 | 32.18 | 30.58 | 26.30 | 49.55% | 50.32% | .13% |
| TK+LD | 2332 | 10.25 | 8.80 | 27.88 | 26.19 | 22.30 | 52.70% | 47.00% | .30% |
| LD | 2326 | 10.30 | 11.80 | 31.25 | 33.30 | 26.45 | 46.43% | 53.53% | .04% |
| LD+NY | 2319 | 18.70 | 17.10 | 51.42 | 50.80 | 41.40 | 51.57% | 48.17% | .26% |
| NY | 2327 | 10.50 | 9.70 | 31.44 | 29.70 | 23.20 | 52.30% | 47.36% | .34% |

Dirección dominante: 5878 alcistas (50.51%), 5734 bajistas (49.27%), 25 empates (.21%). Fracción F/R mediana 78.64%, P10 55.84%, P90 97.09%; 57.10% de fases tienen F/R≥.75. La excursión dominante puede ser de gran proporción, pero no anticipa su dirección. U o D de cero en 1.24% / 1.31%; no equivale a tasa de adverso previo cero (ese evento requiere evaluar el orden). Ambos lados de al menos 20 pips en 3.91% de fases; al menos un lado de 40 pips en 13.95%, umbrales meramente descriptivos, no reglas.

Spearman U,D = −.4695; Pearson = −.2286. Por fase Spearman −.4753 a −.5898. Por año −.4481 a −.6034, todos negativos. Las medianas U y D varían por año (p. ej. 2022 16.0/16.1 vs 2024 9.1/8.9). En las 11.237 elegibles, Spearman U,D −.4712; normalizadas por ATR de apertura −.5068. Medianas U/ATR 1.8420, D/ATR 1.8125. Dependencia retrospectiva negativa; no afirma causalidad ni que las excursiones o la dirección sean predecibles. La normalización solo corresponde a elegibles.

## Próximo experimento propuesto, R10.2

Pronosticar U y D siempre, conjuntamente como objetivo del proyecto aunque inicialmente se ajusten regresores separados, antes de abrir, con las mismas 11.237 fases de entrenamiento elegibles y walk-forward 2020–24 (6449 pruebas) de R09-D1. Comparar referencias de medianas por fase/duración, escala ATR y reparto simétrico de amplitud pronosticada con HGB C11/C122. MAE y pérdidas cuantílicas según objetivo, por lado y fase; medir suma prevista respecto a R como diagnóstico, no sumar cuantiles para obtener cuantiles de R. Separo predicción bilateral de habilidad para identificar qué lado dominará. R10.3 evaluará representaciones conjuntas que respeten no negatividad y U+D=R con escala y reparto. Conservar el candidato de amplitud total R09-D2 como referencia, sin optimizar con 2025–26 ya expuestos por R08.

## Reproducción

caracterizar_excursiones.py, SHA256 a1218723506f305f96c4efad5d342c5a2da6db590f0c11d99f022743367ade31. Usa R09_1_tensores sin descargar M1, no necesita entrenamiento. Opcional --referencia ruta a R06/datos.csv.gz para contraste adicional; realizado localmente. Resultado resultados_R10_1/excursiones.csv contiene etiquetas, metadatos y ATR para elegibles, no una matriz de predictores. Tablas de cuantiles, por fase/duración y año, config, y resumen. Réplica de usuario completada (ver apéndice).

## Réplica Ubuntu

19 diciembre 2026. Consola aportada por el propietario: 11.637 completas, 11.237 elegibles, hashes y cronología PASS; resumen general y cinco fases coinciden con referencia hasta precisión impresa. `paridad R06=False (opcional)` significa que no se suministró --referencia, no que hubiera desacuerdo. La paridad M1/R06 se realizó en la ejecución de referencia. Etiquetas de 2025–26 no evaluadas. R10.1 completado; listo R10.2.
