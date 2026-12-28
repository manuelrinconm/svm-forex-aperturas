# R17.5-A — actualización de alcance limpio con transición Supertrend M1, apertura +5 minutos

Estado: PREPARADO, autorizado por Manuel «ejecutemosla». Pendiente ejecución real WSL. Hipótesis exploratoria específica: el cambio de estado y banda ST durante las cinco primeras velas completas aporta información incremental para alcanzar un objetivo limpio desde la apertura original, por encima de geometría observada y un control histórico fuerte. R17.4 A–E cerradas NO_PASS preapertura. R14.3–5 ya estudió actualización CLEAN, R16 agotó ensayos de simetría/igual distancia; no se afirma novedad universal ni independencia de 2020–24. Se prueba exclusivamente el aporte ST posapertura, sin HIST_TRAY.

## Contrato congelado

- EURUSD BID M1 A4P provisional (zona EET civil EU provisional), 2006–24, 24262 fases exactas de B0E; 6449 fases archivadas 2020–24 para evaluación anual walk-forward, 25 extra excluidas del test. Entrena sólo fases cerradas antes del año test. Mantiene C122_2006 OOF P50 congelado, no reentrena C122 ni consulta 2025–26.
- Ancla O fija. Objetivos 10/20/30/40 pips, adverso máximo 20% de X (2/4/6/8 pips) antes del primer hit; igualdad permitida. Decisión al cierre de las primeras cinco velas M1. Para cada fase/lado/objetivo: resueltos tempranos (seguro/ambiguo/fallido), descartados por adversidad ya excedida, o vivos (pendiente y no excedió). Elegibilidad no usa el futuro. CLEAN=1 sólo si primer hit posterior al minuto 5 y límite superior de adversidad no supera .2X; 0 si no, incluso ambiguo. Etiqueta de sensibilidad POSSIBLE usa límite inferior, sin promoción. Reconciliación exacta de todas las etiquetas multicategoría B0E y rangos originales.
- GEO: logit L2 C=1, estandarización ponderada sólo train, corte z ±8; geometría (distancia restante y al umbral adverso normalizadas ATR, adversidad usada), ATR, lado, dirección/desplazamiento, máxima excursión favorable/adversa del prefijo, rango, longitud del camino de cierres, eficiencia, último retorno, fase y objetivo. Peso igual por fase repartido entre filas vivas.
- GEO_ST: mismos datos, modelo y entrenamiento, agrega cinco columnas: estado actual con signo del candidato, cambio de estado respecto a apertura menos 1 min, cambio de banda / ATR, distancia actual al indicador / ATR, número de giros durante las cinco velas. B selección anual congelada y verificada por hashes y replay (2020/21 M1 ATR10×2, 2022/23 M1 ATR20×2, 2024 M1 ATR10×1.5). Requiere todas las señales contiguas en el intervalo, indicador causal con reset por gap y calentamiento original. Se utiliza una única configuración por fold para train y test. Sin nueva búsqueda ni inversión ex post.
- SCALE64_R17: regla componente SCALE64 del motor R14.5 (motor_congelado.py); adaptación a cohorte ampliada y nuevo C122 P50, no se declara paridad numérica histórica R14.5. Memoria 252 fases cerradas anteriores del mismo tipo/duración, mínimo 63 y P50 positivo. Ficheros leídos en orden cronológico. Escala query P50 / mediana histórica R/ATR; memoria normalizada por ATR previo. 64 vecinos (ambos lados por objetivo, orden reciente primero para empates), distancia euclidiana 3 variables geométricas, suavizado (aciertos+.5)/(n+1), fallback .5 sin vecino elegible, estimación HIT con distancia restante y candidatos pendientes, HIT monótono y CLEAN acotado por HIT. No usa simulación HIST_TRAY. Actualiza memoria sólo tras fase cerrada; si no hay estado suficiente, abstención del contraste pareado.
- Primario: Brier CLEAN ponderado por fase, incluyendo fracasos, tres métodos en exactamente mismas filas vivas (ST y SCALE64 disponibles). Gates: cobertura de fases vivas >=90% cada año, >=100 fases pareadas/año; GEO_ST vs GEO y SCALE64_R17, ambos reducción relativa >=1%, LI IC97.5% >0 (Bonferroni 2 contrastes, familia 95%), >=4/5 años favorables; 10.000 réplicas bootstrap circular de cuatro semanas calendario dentro de cada año, semilla 175. NO_PASS si no satisface; cobertura insuficiente INCONCLUSIVE_COVERAGE. Si PASS, evidencia exclusivamente exploratoria; requerir confirmación genuinamente nueva. No retocar si falla.
- Diagnósticos: sensibilidad POSSIBLE en misma muestra, Brier descriptivo por fase, por objetivo lado de mayor probabilidad entre vivos, empate abstiene; acierto condicionado a ambos vivos y exactamente un CLEAN, hits sobre fases elegibles inclusive NONE, con/sin filtro fijo C122 P50>=X. No son métricas económicas ni gates adicionales. C122 predice rango, no CLEAN ni dirección. No órdenes/backtesting/latencia real. La amplitud y el precio BID no equivalen a P&L.

## Reproducción WSL

Guardar paquete ZIP en Downloads. Entorno ~/.venvs/svm-aperturas-r14/bin/python. SHA256 del ZIP se entrega en chat y en handoff; validar manifiesto de miembros. Directorio nuevo por ejecución; originales intactos. Rutas:

```bash
work="$HOME/auditoria_forex/R17_0"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
pack="/mnt/c/Users/manue/Downloads/R17_5_A_offline.zip"
offline="$work/R17_5_A_offline_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$offline" &&
"$py" -m zipfile -e "$pack" "$offline" &&
(cd "$offline" && sha256sum -c SHA256SUMS.txt) &&
"$py" "$offline/apertura5_ST.py" --self-test &&
"$py" "$offline/apertura5_ST.py" \
  --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
  --labels "$datos/R17_3_B0E_20261222_001306/imagenes_RAW15_preapertura.npz" \
  --forecasts "$datos/R17_C122_20261221_235222/resultados/predicciones_OOF.csv.gz" \
  --prior-b "$datos/R17_4_B_20261222_161734" \
  --out "$datos/R17_5_A_$(date +%Y%m%d_%H%M%S)" --execute
```

Salida informe_R17_5_A.json y predicciones_apertura5_OOF.npz. Tests sintéticos locales 10/10, incluye pipeline integrado por 5 folds, causalidad de prefijo y transición, simetría, límites y riesgo. No son resultados de mercado. Dependencias reutilizadas de R17.4-C, hashes en código y manifiesto. 

ZIP SHA256: `590c1e66e7c8c8cbce3ce4fecd2fa67d10a947644363b197ef349d6350f01ab0`. [Paquete privado offline](https://chatgpt.com/library?file_id=libfile_786adc67270c8191b432d0f5e28bba60&account_id=personal). SHA256 script: `ee4bbeb02d565bdb51d8baba3f2c2727d33da5cc1c7aab6aaa24ddae4848e63d`.
