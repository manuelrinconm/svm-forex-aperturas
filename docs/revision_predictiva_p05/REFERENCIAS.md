# Referencias y matriz de evidencia

[Índice](README.md) · [Aplicación a la propuesta](PROTOCOLO_PROPUESTO.md)

Revisión dirigida, 14 de diciembre de 2026. Se buscaron trabajos primarios en revistas, universidades, NBER y la Reserva Federal por título, DOI y temas de microestructura FX, medición de recorridos, predicción de colas, ranking, calibración, potencia, dependencia y sobreajuste. Se cotejaron fichas editoriales, registros académicos, resúmenes o textos disponibles. El enlace identifica la versión citada. Las entradas FX aportan evidencia sobre divisas. Las entradas de método aportan resultados transferibles bajo supuestos.

No es una revisión sistemática exhaustiva ni una lectura íntegra de todos los artículos. Ninguna publicación se toma como validación directa del evento, de los cortes, de los 30 minutos o de la predictibilidad de EUR/USD BID en estas tres plazas. Los cálculos originales están en [EVIDENCIAS](EVIDENCIAS/).

## Divisas, actividad y heterogeneidad de escala

| N.º | Referencia enlazada | Evidencia, límite y aplicación |
|---|---|---|
| 1 | **Ito y Hashimoto (2006)**. [Intraday seasonality in activities of the foreign exchange markets. Evidence from the electronic broking system](https://doi.org/10.1016/j.jjie.2006.06.005) | FX. La actividad y sus perfiles horarios cambian entre centros. Justifica separar plazas. El mercado interbancario EBS no reproduce la fuente BID del proyecto. |
| 2 | **Andersen y Bollerslev (1998)**. [Deutsche Mark–Dollar Volatility. Intraday Activity Patterns, Macroeconomic Announcements, and Longer Run Dependencies](https://doi.org/10.1111/0022-1082.85732) | FX. Coexisten estacionalidad, anuncios y persistencia. Aplicar controles temporales. El marco alemán y el periodo difieren del EUR/USD actual. |
| 3 | **Chaboud, Chernenko y Wright (2007)**. [Trading Activity and Exchange Rates in High-Frequency EBS Data](https://www.federalreserve.gov/pubs/ifdp/2007/903/default.htm) | FX. La Reserva Federal documenta efectos institucionales y de noticias en EBS, incluido EUR/USD M1. El volumen que estudia es inobservable aquí. |
| 4 | **Engle, Ito y Lin (1988)**. [Meteor Showers or Heat Waves? Heteroskedastic Intra-Daily Volatility in the Foreign Exchange Market](https://doi.org/10.3386/w2609) | FX. El trabajo NBER investiga transmisión de volatilidad entre centros. Motiva remuestrear fechas comunes, sin demostrar transmisión de calidad V2. |
| 5 | **Alizadeh, Brandt y Diebold (2002)**. [Range-Based Estimation of Stochastic Volatility Models](https://doi.org/10.1111/1540-6261.00454) | FX. El rango aporta información de escala bajo supuestos de volatilidad. A30 es un resumen diferente. No identifica persistencia direccional. |
| 6 | **Andersen, Bollerslev, Diebold y Labys (2003)**. [Modeling and Forecasting Realized Volatility](https://doi.org/10.1111/1468-0262.00418) | FX. Construye y pronostica volatilidad realizada desde datos intradía. Respalda controles de escala, sin garantizar magnitud neta ni retroceso limitado. |
| 7 | **Corsi (2009)**. [A Simple Approximate Long-Memory Model of Realized Volatility](https://doi.org/10.1093/jjfinec/nbp001) | Método. Las componentes de diferente duración pueden capturar persistencia. La extrapolación a 30 y 60 minutos es una hipótesis del proyecto. |
| 8 | **Hashimoto, Ito, Ohnishi, M. Takayasu, H. Takayasu y Watanabe (2012)**. [Random walk or a run. Market microstructure analysis of foreign exchange rate movements based on conditional probability](https://doi.org/10.1080/14697681003792237) | FX. Distingue rachas en transacciones y cotizaciones. Impide trasladar mecánicamente resultados tick a cierres BID M1. |

## Trayectorias, extremos y pérdidas

| N.º | Referencia enlazada | Evidencia, límite y aplicación |
|---|---|---|
| 9 | **McNeil y Frey (2000)**. [Estimation of tail-related risk measures for heteroscedastic financial time series. An extreme value approach](https://doi.org/10.1016/S0927-5398(00)00012-8) | Método. Modelan extremos tras tratar heterocedasticidad. Faltan excesos para justificar una ley asintótica sobre el evento conjunto. |
| 10 | **Goldberg y Mahmoud (2017)**. [Drawdown. From Practice to Theory and Back Again](https://doi.org/10.1007/s11579-016-0181-9) | Método. El retroceso depende del orden de la trayectoria. El máximo orientado por el signo final y las cotas OHLC son convenciones propias de V2. |
| 11 | **Bandt y Pompe (2002)**. [Permutation Entropy. A Natural Complexity Measure for Time Series](https://doi.org/10.1103/PhysRevLett.88.174102) | Método. Patrones ordinales capturan estructura. Pocas ternas y empates en M1 limitan la estimación de complejidad. |
| 12 | **Hamilton (1989)**. [A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle](https://doi.org/10.2307/1912559) | Método. Introduce cambios de estado latente en economía. Dos años de aplicación interna no identifican regímenes financieros estables. |
| 13 | **Gneiting (2011)**. [Making and Evaluating Point Forecasts](https://doi.org/10.1198/jasa.2011.r10138) | Método. La pérdida debe corresponder al funcional. MAE evalúa medianas. No puede resolver por sí solo la prioridad de una cola conjunta. |
| 14 | **Gneiting y Raftery (2007)**. [Strictly Proper Scoring Rules, Prediction, and Estimation](https://doi.org/10.1198/016214506000001437) | Método. Las reglas propias incentivan informar una distribución honesta. Brier evalúa frecuencia condicional. La selección requiere métricas separadas. |
| 15 | **Gneiting y Ranjan (2011)**. [Comparing Density Forecasts Using Threshold- and Quantile-Weighted Scoring Rules](https://doi.org/10.1198/jbes.2010.08110) | Método. Permite enfatizar regiones de una distribución con pérdidas coherentes. No proporciona un corte financiero natural. |
| 16 | **Lerch, Thorarinsdottir, Ravazzolo y Gneiting (2017)**. [Forecaster’s Dilemma. Extreme Events and Forecast Evaluation](https://doi.org/10.1214/16-STS588) | Método. Evaluar sólo sobre extremos realizados puede sesgar la comparación. Puntuar todas las emisiones y seleccionar mediante información previa. |

## Orden, cobertura y calibración

| N.º | Referencia enlazada | Evidencia, límite y aplicación |
|---|---|---|
| 17 | **El-Yaniv y Wiener (2010)**. [On the Foundations of Noise-free Selective Classification](https://jmlr.org/beta/papers/v11/el-yaniv10a.html) | Método. Formaliza el compromiso entre cobertura y riesgo. Sus garantías sin ruido no se trasladan a series con ambigüedad intravela. |
| 18 | **Clémençon y Vayatis (2007)**. [Ranking the Best Instances](https://www.jmlr.org/papers/v8/clemencon07a.html) | Método. Distingue la parte superior del orden de la clasificación global. Un corte anual retrospectivo necesita adaptación temporal para ser utilizable. |
| 19 | **Saito y Rehmsmeier (2015)**. [The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets](https://doi.org/10.1371/journal.pone.0118432) | Método. La precisión muestra el coste estadístico de falsos positivos con clases desiguales. Su valor depende de la prevalencia del año. |
| 20 | **Van Calster et al. (2019)**. [Calibration. The Achilles heel of predictive analytics](https://doi.org/10.1186/s12916-019-1466-7) | Método. La calibración tiene distintos niveles. Trasladar diagnósticos de riesgo clínico con cautela y sin importar sus tolerancias. |
| 21 | **Koenker y Bassett (1978)**. [Regression Quantiles](https://doi.org/10.2307/1913643) | Método. La pérdida asimétrica apunta a cuantiles condicionales. Dos cuantiles marginales no fijan una probabilidad conjunta. |
| 22 | **Dimitriadis, Gneiting y Jordan (2021)**. [Stable reliability diagrams for probabilistic classifiers](https://doi.org/10.1073/pnas.2016191118) | Método. Los diagramas estables reducen sensibilidad a intervalos arbitrarios. Sus bandas deben adaptarse a fechas dependientes. |
| 23 | **Manski y Tamer (2002)**. [Inference on Regressions with Interval Data on a Regressor or Outcome](https://doi.org/10.1111/1468-0262.00294) | Método. Motiva identificar parcialmente cuando sólo hay intervalos. Las cotas de frecuencias de este informe se deducen directamente de la inclusión de eventos. |
| 24 | **Brier (1950)**. [Verification of Forecasts Expressed in Terms of Probability](https://journals.ametsoc.org/view/journals/mwre/78/1/1520-0493_1950_078_0001_vofeit_2_0_co_2.xml) | Método. Verificación cuadrática de probabilidades. Se adopta la versión binaria de una sola componente. No mide utilidad monetaria. |

## Inferencia con dependencia y múltiples requisitos

| N.º | Referencia enlazada | Evidencia, límite y aplicación |
|---|---|---|
| 25 | **Newey y West (1987)**. [A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix](https://doi.org/10.2307/1913610) | Método. Covarianza robusta a dependencia y heterocedasticidad. El rezago 9 de P05 requiere análisis de sensibilidad y no proviene del artículo. |
| 26 | **Politis y Romano (1991)**. [A Circular Block-Resampling Procedure for Stationary Data](https://statistics.stanford.edu/technical-reports/circular-block-resampling-procedure-stationary-data) | Método. Informe de Stanford sobre bloques circulares. Preserva dependencia local bajo estabilidad. La unión artificial de fin e inicio de año es una limitación. |
| 27 | **Giacomini y White (2006)**. [Tests of Conditional Predictive Ability](https://doi.org/10.1111/j.1468-0262.2006.00718.x) | Método. Analiza diferencias predictivas condicionales. Un ajuste expansivo y selección adaptativa requieren comprobar condiciones antes de importar su distribución. |
| 28 | **Diebold y Mariano (1995)**. [Comparing Predictive Accuracy](https://doi.org/10.1080/07350015.1995.10524599) | Método. Compara pérdidas emparejadas con dependencia. La prueba estándar no resuelve por sí sola modelos anidados, múltiples comparaciones ni cocientes de precisión. |
| 29 | **Holm (1979)**. [A Simple Sequentially Rejective Multiple Test Procedure](https://www.jstor.org/stable/4615733) | Método. Control secuencial del error familiar con valores p válidos. No repara selección de hipótesis tras observar datos. |
| 30 | **Berger y Hsu (1996)**. [Bioequivalence Trials, Intersection–Union Tests and Equivalence Confidence Sets](https://www.public.asu.edu/~rlberge1/papers/statsci96.pdf) | Método. Justifica exigir todos los componentes de una afirmación conjuntiva. No ampara proclamar superioridad de componentes aislados. |
| 31 | **White (2000)**. [A Reality Check for Data Snooping](https://doi.org/10.1111/1468-0262.00152) | Método. La búsqueda de reglas sesga la comparación del ganador. Conservar hipótesis intentadas y evaluación nueva. No se ejecutó esta prueba. |
| 32 | **Morris, White y Crowther (2019)**. [Using simulation studies to evaluate statistical methods](https://doi.org/10.1002/sim.8086) | Método. Exige explicitar generador, estimando, método, rendimiento e incertidumbre Monte Carlo. No fija la alternativa útil del proyecto. |

## Validez temporal y límites de la información

| N.º | Referencia enlazada | Evidencia, límite y aplicación |
|---|---|---|
| 33 | **Phipson y Smyth (2010)**. [Permutation P-values Should Never Be Zero. Calculating Exact P-values When Permutations Are Randomly Drawn](https://doi.org/10.2202/1544-6115.1585) | Método. Motiva la corrección de una unidad al contar extremos. No vuelve exacto el contraste por bloques en series financieras. |
| 34 | **Tashman (2000)**. [Out-of-sample tests of forecasting accuracy. An analysis and review](https://doi.org/10.1016/S0169-2070(00)00065-0) | Método. Examina orígenes de pronóstico y diseño de evaluación. El carácter ya explorado de 2020–2024 impide confirmar independientemente. |
| 35 | **Cawley y Talbot (2010)**. [On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation](https://www.jmlr.org/beta/papers/v11/cawley10a.html) | Método. La propia selección puede sobreajustarse. Restringir modelos y separar pliegues internos del examen final. |
| 36 | **Rossi (2013)**. [Exchange Rate Predictability](https://doi.org/10.1257/jel.51.4.1063) | FX. Revisión de sensibilidad a predictores, horizontes y periodos. Las conclusiones sobre tipos de cambio no deciden la predictibilidad del recorrido a 30 minutos. |
| 37 | **Patton (2011)**. [Volatility forecast comparison using imperfect volatility proxies](https://doi.org/10.1016/j.jeconom.2010.03.034) | Método. Las mediciones imperfectas pueden alterar comparaciones. Las cotas intravela no se suponen proxies insesgados de una magnitud latente. |
| 38 | **Aït-Sahalia, Mykland y Zhang (2005)**. [How Often to Sample a Continuous-Time Process in the Presence of Market Microstructure Noise](https://doi.org/10.1093/rfs/hhi016) | Método. El ruido afecta la inferencia de alta frecuencia. No determina el muestreo óptimo para estas aperturas BID ni recupera ticks inexistentes. |
| 39 | **Andersen, Bollerslev, Diebold y Vega (2002)**. [Micro Effects of Macro Announcements. Real-Time Price Discovery in Foreign Exchange](https://doi.org/10.3386/w8959) | FX. El documento NBER estudia respuestas cambiarias a sorpresas. Motiva incertidumbre posterior al corte, sin incorporar calendarios al piloto. |

## Modelos y estabilidad de las comparaciones

| N.º | Referencia enlazada | Evidencia, límite y aplicación |
|---|---|---|
| 40 | **Friedman, Hastie y Tibshirani (2010)**. [Regularization Paths for Generalized Linear Models via Coordinate Descent](https://doi.org/10.18637/jss.v033.i01) | Método. Regularización de modelos lineales generalizados. Apoya una familia de modelos, sin determinar el valor de λ ni el optimizador elegido. |
| 41 | **Wood (2011)**. [Fast stable restricted maximum likelihood and marginal likelihood estimation of semiparametric generalized linear models](https://doi.org/10.1111/j.1467-9868.2010.00749.x) | Método. Estimación de suavidad en modelos aditivos. Añadir suavizadores implica más decisiones y precisa datos suficientes. |
| 42 | **Breiman (2001)**. [Random Forests](https://doi.org/10.1023/A:1010933404324) | Método. Agregación de árboles aleatorizados. La evidencia general de clasificación no implica buena calibración de eventos financieros escasos. |
| 43 | **Friedman (2001)**. [Greedy Function Approximation. A Gradient Boosting Machine](https://doi.org/10.1214/aos/1013203451) | Método. Ajuste aditivo secuencial flexible. Su complejidad requiere control temporal de hiperparámetros. |
| 44 | **Cortes y Vapnik (1995)**. [Support-Vector Networks](https://doi.org/10.1007/BF00994018) | Método. Clasificación por margen. Un margen no es la probabilidad del evento conjunto. |
| 45 | **Künsch (1989)**. [The Jackknife and the Bootstrap for General Stationary Observations](https://doi.org/10.1214/aos/1176347265) | Método. Remuestreo por bloques para dependencia. Los cambios de régimen y dos años fuente limitan su extrapolación. |
| 46 | **Giacomini y Rossi (2010)**. [Forecast comparisons in unstable environments](https://doi.org/10.1002/jae.1177) | Método. Una media puede ocultar variación temporal de la ventaja. Reportar efectos por año y plaza, sin buscar el subperiodo de mayor mejora. |
