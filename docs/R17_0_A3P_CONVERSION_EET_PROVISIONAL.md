# R17.0-A3P — Conversión provisional EET a UTC sin reexportar

Corte 21-12-2026 (Colombia). Manuel decidió «No nos compliquemos más, tomemos la zona horaria que tienen los archivos y hacemos la conversión». Por tanto, A3.1 de seis exportaciones se aplaza voluntariamente; no se declara superado. Se permite materialización derivada PROVISIONAL, exclusivamente para preparación técnica, sin certificar UTC ni semántica de inicio de vela ni cobertura. 14/14 hashes OK después del traslado. Originales inmutables en `C:\Estrategia SVM Quant\Datos\Pares de divisas`; no reeditar ni reemplazar.

## Regla horaria y comprobación interna

[JFTimeZone](https://www.dukascopy.com/client/javadoc3/com/dukascopy/api/JFTimeZone.html) describe EET con desplazamientos +2/+3. [Formación de velas](https://wiki.dukascopy.com/es/manuals/jforex4-desktop/trading-sessions-logic) explica el uso histórico de reglas estadounidenses en la definición de EET de inicio de día; [Preferencias](https://wiki.dukascopy.com/es/manuals/jforex4-desktop/preferences) diferencia presentación e inicio de día. No se deduce de ello qué regla exacta utilizó el exportador de M1 para etiquetar cada fecha histórica.

Se conservan los timestamps EET originales y se cotejan tres reglas sólo con los huecos semanales de EURUSD BID 2006–2024 (sin precios ni holdout para seleccionar), tras hash original completo: UTC+2 fijo, EET/EEST civil Europe/Helsinki, EET +2/+3 con DST America/New_York. Las reglas se invierten con detección de horas locales inexistentes y ambiguas. Criterio preestablecido: candidatos separados por 36–84 h entre viernes/sábado local y domingo/lunes local; ambos extremos deben corresponder dentro de 5 minutos al viernes 16:59 y domingo 17:00 Nueva York. Elegir única regla con >=70% de huecos concordantes, >=20 concordancias exclusivas frente a cada rival y <=2 a favor de cada rival en sentido inverso. Es un diagnóstico de consistencia de calendario, no cotejo independiente de precios/UTC; no clasifica todos los huecos como cierres. Si no se distingue regla, generar informe UTC_UNRESOLVED_NO_CONVERSION y no materializar. No elegir por rendimiento. Registrar SHA de tzdata IANA usado.

## Conversión derivada

Código `research/R17_0_A3P/convertir_eet.py` commit 8b659935644fff5c2842fb1647442e8359beee25, SHA256 `499a55d8ffb609c06772f27e60c5d60f624a33e2489b6a6bc992fb1b0c98b9e6`. 7/7 pruebas sintéticas PASS local Python 3.12.16; tres regímenes y selección sintética, ambigüedad temporal, comprobación por minuto en días de transición, empate, decodificación exacta, conversión/cuarentena/reserva/hash. El recibo A2 real agregado adjunto se validó contra su SHA y 14 hashes; no se ejecutó conversión de la biblioteca nueva en esta sesión. Código GitHub cotejado byte a byte. No dependencias adicionales a Python 3.11+ y tzdata IANA. Preflight espacio 10 GiB libres (estimación operativa conservadora, no garantía del tamaño final).

Se requiere A2 local `$HOME/auditoria_forex/R17_0/escaneo_A2_20261221_190928/informe_A2.json`, SHA256 exacto 3b0c6031681eb855d1e6e4642625d426814ca117d662f50b47dea3f4143cdd3b y los 14 índices TSV originales de cuarentena A2 de esa carpeta. A1 exacto verificado. No cambiar/elegir manifiestos. Releer cada fuente completa sólo para materializar y verificar SHA, bytes, filas y estabilidad. Se respetan los 81.691 punteros de cuarentena A2, cotejando SHA/offset/longitud, no se imputan datos. Las horas temporalmente no unívocas adicionales se excluyen y contabilizan. Si cronología UTC no crece estrictamente, se bloquea. OHLCV exactos en decimal sin floats; con 11 campos se usa única partición 2+2+2+2 ya validada en A2; para anchuras variables se reutiliza candidatos A1. El programa escribe un CSV gzip por cada original con timestamp UTC, EET original, línea fuente y OHLCV hasta 2024 (corte local y UTC). 2025–26 sólo integridad/timestamps, sin materializar precios del holdout. Conciliación por archivo y año local, hashes de salidas. Ante fallo conserva estado parcial claramente bloqueado; no usar salidas parciales. Sólo COMPLETE_PROVISIONAL indica ejecución técnica completa, no certificación científica.

## Ejecución única en WSL

```bash
work="$HOME/auditoria_forex/R17_0"
repo="$HOME/proyectos/svm-forex-aperturas"
datos="/mnt/c/Estrategia SVM Quant/Datos"
git -C "$repo" fetch origin research/caracterizacion-sesiones &&
git -C "$repo" show 8b659935644fff5c2842fb1647442e8359beee25:research/R17_0_A3P/convertir_eet.py > "$work/convertir_eet.py" &&
printf '%s\n' "499a55d8ffb609c06772f27e60c5d60f624a33e2489b6a6bc992fb1b0c98b9e6  $work/convertir_eet.py" | sha256sum -c - &&
python3 "$work/convertir_eet.py" --self-test &&
python3 "$work/convertir_eet.py" \
  --source "$datos/Pares de divisas" \
  --a2-report "$work/escaneo_A2_20261221_190928/informe_A2.json" \
  --output-dir "$datos/R17_UTC_PROVISIONAL_$(date +%Y%m%d_%H%M%S)"
```

Devolver únicamente informe agregado `informe_A3P.json` y terminal. No publicar precios ni CSV derivados en GitHub. Tras revisar, sincronizar por timestamps y evaluar BID/ASK, cobertura efectiva y cuarentena antes de nuevos experimentos. A3.1 queda APLAZADA (no PASS); R17 A3P NOT_RUN con los crudos reales. A4 certificada sigue bloqueada: el cambio autoriza artefactos técnicos provisionales, no entrenamiento/backtest ni conclusiones sobre sesiones, GEOM_R50 permanece congelado y 2025–26 restringido. No se altera S00–S06 de svm-forex-quant.
