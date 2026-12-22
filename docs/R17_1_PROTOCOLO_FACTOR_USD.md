# R17.0-A4P cierre y R17.1 — prerregistro de orientación incremental con factor USD
Corte: 21-12-2026 Colombia. Manuel entregó terminal WSL: 4/4 pruebas A4P PASS; COMPLETE_PROVISIONAL; 7.115.877 minutos unión, 7.040.133 completos 14/14 (98.9356%), 99.544.843 observaciones reconciliadas (sin pérdida por unión), 77.435 celdas feed/minuto ausentes frente a producto calendario unión x14. BID/ASK por par: AUDUSD 7.115.796, EURUSD 7.115.792, GBPUSD 7.115.377, NZDUSD 7.115.877, USDCAD 7.114.784, USDCHF 7.114.862, USDJPY 7.042.852. AUDUSD ASK<BID en 4.629 open y 3.436 close; otros cero en ambas métricas. No inferir número de minutos distintos de la suma ni spreads tick ejecutables. No corregir ni eliminar indiscriminadamente; R17.1 usa sólo BID. Informe local `/mnt/c/Estrategia SVM Quant/Datos/R17_PANEL_PROVISIONAL_20261221_215111/informe_A4P.json`; evidencia terminal, JSON detallado no recibido. Sin certificación UTC independiente, A4P PASS técnico provisional, A4 certificada bloqueada.

## Hipótesis única, previamente al cálculo
R16.15-D cerró exploración univariada por saturación práctica; se dispone de nueva información sincronizada. Pregunta central incremental: un factor contemporáneo de debilitamiento del USD medido con seis pares externos contiene información para predecir orientación de las excursiones futuras desde C a igual distancia, adicional al EURUSD. No es causalidad ni recomendación operativa. Aplicar una sola señal, no selección de pares por resultados. En decisión t=start+h, r_i=10.000 log(BID_close(t-2min)/BID_close(t-32min)); exigir presencia finita positiva de ambos timestamps exactos (no imputación; retorno entre endpoints, no afirmar continuidad intraventana). Se aplica retardo adicional para no usar velas aún no disponibles. Factor promedio igual ponderado de GBPUSD,AUDUSD,NZDUSD,-USDCAD,-USDCHF,-USDJPY. Sólo información predecisión; usar bid. No usar ASK, volumen, otros factores, optimización ni 2006–15 para este primer contraste, ni 2025–26. La extensión histórica posterior requiere otro protocolo.

## Referencia inmutable y cohorte
Generador `research/R17_1/generar_referencia.py`, SHA256 087ff194fbc9387d31f9f1375eac285dbecca5e4b172f7475e546c8676e3019f, commit e2015af77fcfc17c24e438aec9f5ac246f4c2668. Se ejecutó con checkpoint certificado R16.15-C recortado; verificó seis SHA. 11.237 fases 2016–24; 25.264 emisiones originales OOF (6449/6449/6449/5917) y pérdidas final desde O GEOM_R50 replicadas, error máximo 6.661338147750939e-16 respecto A. No entrenamiento nuevo ni etiquetas 2025+. Artefacto privado [R17_1_referencia_GEOM_R50.npz](https://chatgpt.com/library?file_id=libfile_b5a18b1f9e248191bb0683f1df0b1143&account_id=personal), 2.895.285 bytes, SHA256 0fd3aaa6d3f39fc555e0478c582822b072350214d9f1b71e99683843f999542e. Contiene calendario, SHA OHLC BID de cada fase, dos atributos de prefijo (d/ATR y (a-b)/(a+b)), etiquetas por h, máscaras pendientes y probabilidades de escenarios orientados arriba/abajo para GEOM. No cotizaciones crudas ni pesos. No subir a Git. El programa verifica por fase SHA de OHLC en unidades 1e-5 y todos sus timestamps de nuevo EURUSD BID vs referencia, preservando cohorte certificada original y no retocando GEOM. Exclusión retrospectiva por falta/paridad de fase completa es de adjudicación, no regla operable ex ante; reportar cobertura respecto universo histórico y no declarar representatividad si cambia. No sustituir la fuente de referencia con datos provisionales.

## Controles y entrenamiento
H=5/15/30/60 min, fases duración>h, 2016–19 entrenamiento inicial, 2020–24 evaluación anual walk-forward expandiendo sólo fases cerradas antes de inicio de año evaluado. LogisticRegression C=1, lbfgs, max_iter=1000, random_state=171, StandardScaler ajustado sólo con entrenamiento, sin selección de hiperparámetros. Etiqueta binaria F_U>F_D sobre casos F_U != F_D; empate excluido de ajuste pero incluido en evaluación de probabilidad conjunta. Por h:
- GEOM_R50: masa 0.5 arriba/abajo (referente histórico OOF).
- OWN: probabilidad orientación mediante 3 atributos EURUSD (d/ATR, asimetría observada de prefijo, retorno propio 30 minutos).
- USD_FACTOR: mismos 3 atributos + factor externo definido. Mismo entrenamiento, muestra y modelo para OWN y USD_FACTOR.
Para cada par de escenarios de la memoria original, orientar magnitudes max/min y min/max, peso uniforme interno y sumar probabilidades con masa p y 1-p según orientación estimada. Conserva magnitud y masas totales, no recalibra R50 ni memoria. Predicciones simétricas exactamente para p=0.5. Evaluación futura desde C (T=10,20,30,40 pips); diagnóstico final desde O con máscaras doblemente pendientes, y Brier binario orientación entre casos desiguales.

## Métrica y decisión
8 contrastes primarios = 4 h x 2 referencias (GEOM_R50 y OWN), Brier suma cuatro estados promedio T por fase/h desde C, reducción relativa 1-media candidata/media ref. Muestra común incluyendo GEOM; no sumar h/T como casos independientes. Bootstrap circular semanal lunes UTC bloques 8 semanas, 50.000 réplicas semilla 171; IC familiar Bonferroni bilateral 95% para 8 (percentiles 0.3125 y 99.6875). Gate exploratorio por h: ambas reducciones puntuales >=1%, LI simultáneo >0, 5/5 años favorables contra cada referencia, >=95% cobertura común por año respecto universo original. Si cobertura <80% en algún año/h no ajustar ese h; 80–95% permitir sólo diagnóstico INCONCLUSIVE_COVERAGE, sin PASS. Entrenamiento mínimo 100 casos y ambas clases; IC indefinible/denominador cero INCONCLUSO. Positivo sólo candidato exploratorio, nunca confirmatorio porque histórico reutilizado y UTC provisional. No sustituir GEOM_R50, no rentabilidad ni trade. B1/B independiente. Resultados negativos se conservan sin rescatar hiperparámetros.

## Implementación y ejecución
Código `research/R17_1/experimento.py`, commit e1499df34601bfb5a2a6b58fba419409309486ca, SHA256 0b0fbc277e55f3cc060baa00de5b8ffd739fd290828df8294a6af3d4b6cb5605. 5/5 pruebas sintéticas PASS; ensayo completo de ajuste anual y bootstrap con datos fabricados PASS; código remoto cotejado exacto; prueba histórica con panel nuevo NOT_RUN. Comprueba informe A4P frente a terminal, SHA de referencia y paneles usados, cronología/fechas, conserva sólo un año y cola previa en memoria. Requiere numpy/pandas/scikit-learn; versiones se registran. Sin utilizar datos 2025–26. Salida exclusivamente JSON agregado; no subir precios ni características. 
Guardar el archivo privado NPZ en `C:\Estrategia SVM Quant\Datos`. No es descarga de mercado nueva; es referencia reducida derivada del checkpoint ya existente. Ejecutar tras autorizar el ensayo:

```bash
work="$HOME/auditoria_forex/R17_0"
repo="$HOME/proyectos/svm-forex-aperturas"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
[ -x "$py" ] || py=python3
git -C "$repo" fetch origin research/caracterizacion-sesiones &&
git -C "$repo" show e1499df34601bfb5a2a6b58fba419409309486ca:research/R17_1/experimento.py > "$work/experimento_R17_1.py" &&
printf '%s\n' "0b0fbc277e55f3cc060baa00de5b8ffd739fd290828df8294a6af3d4b6cb5605  $work/experimento_R17_1.py" | sha256sum -c - &&
"$py" "$work/experimento_R17_1.py" --self-test &&
"$py" "$work/experimento_R17_1.py" \
  --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
  --reference "$datos/R17_1_referencia_GEOM_R50.npz" \
  --out "$datos/R17_1_resultados_$(date +%Y%m%d_%H%M%S)" --execute
```

Devolver terminal e informe R17.1 agregado. La ejecución de --execute por Manuel implica aprobación específica del alcance retrospectivo. No iniciar entrenamiento automáticamente por asistente con los nuevos datos. Sin cambios en svm-forex-quant S00–S06.
