# R17.4-D — Supertrend multitemporal preapertura (protocolo congelado)
22-12-2026, Colombia. Manuel ratificó con «continuemos» el contraste D propuesto tras C NO_PASS. Última hipótesis de esta familia antes de discutir nueva información posapertura. Aún no ejecutado sobre el panel histórico ampliado. No decisión de trading.

## Hipótesis y diseño
- C y selección B anual congelados. Dos marcos adicionales M5 y M15 fijos ATR10 × 3 (benchmark A, sin búsqueda). Seis columnas: signo, (cierre − banda ST)/ATR y producto signo B seleccionado × signo del marco, por cada marco. Conservar las 7 columnas C, signo B y base fase/objetivo; mismo logit L2 C=1, ponderación por fase y misma purga anual. Reajustar coeficientes del modelo anidado D sólo en pasado, no cambiar C.
- Estado con ATR Wilder semilla SMA, reset por gap, warmup 30 barras. Último límite exacto de barra completa <= apertura − 1 min, sin estado obsoleto. Signo de ambos marcos debe cotejarse exactamente con grid B en 24262 fases. Distancia no disponible si estado ausente; ambos marcos y C completos requeridos para D completo. Escala de seis columnas sólo fases completas del train, desviación cero=1, clip ±8; extra estandarizada cero en train si falta. En test fallback exacto C si cualquier componente falta. C se carga por SHA de inputs ya generados y se vuelve a entrenar para comprobar paridad OOF <=1e-9 (incl. BASE y B); C congelado como referencia y fallback.
- Universo B0E 24262 fases 2006–24; 6449 archivo test 2020–24 (25 adicionales no test). Misma etiqueta objetiva UP/DOWN válida por X=10/20/30/40 pips, adversidad máxima .2X hasta primer alcance, no usar etiqueta futura para inferencia. C122 P50>=X sólo filtro descriptivo congelado (no feature, no nuevo entrenamiento). No HIST_TRAY, otras divisas, imágenes ni 2025–26.
- Primario Brier dirección condicional por fase en todos los objetivos válidos; comparadores moneda .25, BASE y C. Cada uno exige mejora relativa >=1%, LI IC95>0 (10000 bootstrap emparejados estratificado por año, bloques 4 semanas) y >=4/5 años favorables; cobertura anual >=90% y >=100 fases válidas/año. Mismo universo con fallback. Accuracy por fila y C122 secundarios, tasas lado elegido sobre conocidos, no retornos. No ajuste de filtros, parámetros, ni elección ex post. Si NO_PASS cerrar familia preapertura ST; si insuficiencia cobertura, INCONCLUSIVE_COVERAGE; si EXPLORATORY_PASS aún precisa confirmación verdaderamente nueva. Reutilización 2020–24 no permite conclusión prospectiva, 2025–26 vistos en otras etapas.
- Código commit a2c6412d99eb3290e10440c205f94033f6e4ce39, SHA 8176d19b04ca10e160139e95ec59e1a08fbb4af278842a58950561005c9cdce8. Dependencias exactas C/A-fix1/ampliar_C122 verificadas por SHA. 6/6 tests locales: distancia manual, causalidad por prefijo/reset/reserva temporal, concordancia y ausencia, escala train, e2e sintético con fallback/máscara, perturbación etiquetas futuras sin cambiar predicción. Smoke técnico primeras 100000 velas cache reconstruido 2016: 334 puntos, 320 M5, 306 M15, 306 ambos; paridad de signo con referencia recalculada en smoke (la paridad con grid B real se ejecutará en WSL). No resultado predictivo real.
- [R17_4_D_offline.zip](https://chatgpt.com/library?file_id=libfile_94961853a5688191afb2b08c407a779b&account_id=personal), SHA 3f7eede9a7ab176a3cf10bc7c0dc117fdfbf63eebebd2bf1d9bfbb3d2f2cd571.

## Ejecutar en WSL sin conexión
```bash
work="$HOME/auditoria_forex/R17_0"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
pack="/mnt/c/Users/manue/Downloads/R17_4_D_offline.zip"
offline="$work/R17_4_D_offline_$(date +%Y%m%d_%H%M%S)"
echo "3f7eede9a7ab176a3cf10bc7c0dc117fdfbf63eebebd2bf1d9bfbb3d2f2cd571  $pack" | sha256sum -c - &&
mkdir -p "$offline" &&
"$py" -m zipfile -e "$pack" "$offline" &&
(cd "$offline" && sha256sum -c SHA256SUMS.txt) &&
"$py" "$offline/multitemporal_ST.py" --self-test &&
"$py" "$offline/multitemporal_ST.py" \
  --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
  --labels "$datos/R17_3_B0E_20261222_001306/imagenes_RAW15_preapertura.npz" \
  --forecasts "$datos/R17_C122_20261221_235222/resultados/predicciones_OOF.csv.gz" \
  --prior-b "$datos/R17_4_B_20261222_161734" \
  --prior-c "$datos/R17_4_C_20261222_162757" \
  --out "$datos/R17_4_D_$(date +%Y%m%d_%H%M%S)" --execute
```
Pendiente informe_R17_4_D.json, predicciones_ST_multi_OOF.npz y features_ST_multi.npz, hashes y gates. No publicar archivos privados de datos en GitHub.
