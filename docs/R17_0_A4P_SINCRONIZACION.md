# R17.0-A3P resultado y R17.0-A4P — sincronización provisional

Fecha 2026-12-21 (Colombia). Evidencia aportada por Manuel, terminal WSL en Texto pegado(9).txt: 7/7 pruebas del conversor PASS; 987 fines de semana candidatos 2006–24; FIXED_2 384, EET_CIVIL_EU 984, EET_US_DST 884; exclusivas EU vs fijo 600, EU vs US 100, inversas 0. Regla seleccionada EET_CIVIL_EU, concordancia 99.696%, diagnóstico interno de calendario, no cotejo UTC independiente. 14/14 archivos procesados, COMPLETE_PROVISIONAL; 99.544.843 filas escritas, 81.691 cuarentena A2, 10.302.922 holdout no materializado, suma 109.929.456 (exacta). No temporalmente ambiguas adicionales en resumen. Informe local `/mnt/c/Estrategia SVM Quant/Datos/R17_UTC_PROVISIONAL_20261221_201340/informe_A3P.json`; JSON detallado aún no recibido, ni CSV nuevos leídos por el asistente. Evidencia terminal y reconciliación contra A2 respaldan cierre técnico provisional; A3.1 aplazada, semántica de timestamp UNVERIFIED.

## A4P

Código `research/R17_0_A4P/sincronizar.py` commit 39f32cbe2653380c32beaf0e976c24518187a268, SHA256 a2a3af5580485fcc17110ef91333ee14eed88477d3ec0c0ab2a5fe21a194b3ec; 4/4 tests sintéticos PASS (join externo con ausencia y reconciliación, duplicado, hash, cruce endpoints). Código remoto exacto cotejado. Valida informe A3P local contra terminal y A2 SHA fijo, 14 nombres, SHA y tamaños de salidas; compara filas escritas/cuarentena/holdout por fuente con A2. Lee sólo artefactos pre-2025. Join externo de los 14 streams por timestamp UTC (estrictamente creciente por stream), conserva timestamp EET y OHLCV de cada par/lado en 70 columnas (72 con tiempos). Valores ausentes quedan vacíos, nunca imputados ni reemplazados por 0. Se guarda CSV gzip por año UTC 2006–2024. Cada stream contabilizado exactamente una vez, verifica primer/último timestamp y estabilidad de origen al terminar. Reporta unión común, cobertura, coincidencias BID/ASK, ASK menor que BID en open/close por par y año; diferencia de endpoints M1, no spread de ejecución de ticks. Cruces no reparados ni eliminados: analizar después. Conserva linaje a partir de timestamps únicos y hash de entrada A3P; línea fuente recuperable de cada stream A3P. Requiere 6 GiB libres, Python 3.11+ sin nuevas dependencias. Salida nueva, informe y SHA por año. Si falla, no usar paneles parciales. No datos 2025–26, no características ni entrenamiento, no inferir disponibilidad de velas ni calendario certificado. A4P real NOT_RUN; A4 certificada sigue bloqueada.

## WSL paso único

```bash
work="$HOME/auditoria_forex/R17_0"
repo="$HOME/proyectos/svm-forex-aperturas"
datos="/mnt/c/Estrategia SVM Quant/Datos"
git -C "$repo" fetch origin research/caracterizacion-sesiones &&
git -C "$repo" show 39f32cbe2653380c32beaf0e976c24518187a268:research/R17_0_A4P/sincronizar.py > "$work/sincronizar.py" &&
printf '%s\n' "a2a3af5580485fcc17110ef91333ee14eed88477d3ec0c0ab2a5fe21a194b3ec  $work/sincronizar.py" | sha256sum -c - &&
python3 "$work/sincronizar.py" --self-test &&
python3 "$work/sincronizar.py" \
  --source "$datos/R17_UTC_PROVISIONAL_20261221_201340" \
  --a2-report "$work/escaneo_A2_20261221_190928/informe_A2.json" \
  --output-dir "$datos/R17_PANEL_PROVISIONAL_$(date +%Y%m%d_%H%M%S)"
```

Compartir terminal e informe A4P agregado; no precios ni paneles. Después revisar cobertura y semántica, reproducir baseline R17.1 exploratorio con períodos y muestras comparables; definir protocolo antes de entrenar. Mantener GEOM_R50 congelado y B1/B separado. R17.1–R17.6 son propuestas, no ensayos efectuados ni autorizados por este cambio técnico.
