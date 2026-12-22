
# R17.4-B — Optimización Supertrend anidada preapertura
22-12-2026. A-fix1 completado NO_PASS ([resultado](R17_4_A_PROTOCOLO_SUPERTREND_FIJO.md)). Continuar alternativa prevista R17.4-B una vez, sin adoptar ni elegir M1 por resultado descriptivo. Este protocolo y código se fijan antes de ejecutar B real. No se consultan etiquetas nuevas, no 2025–26, HIST_TRAY, imágenes ni trading; histórico 2020–24 reutilizado exploratorio.

- Hipótesis única: selección cronológica de parámetros de la regla Supertrend probabilística puede superar referencia aleatoria, logística base y M5 fijo A antes de apertura. Cuadrícula previa exacta 3 marcos M1/M5/M15 × ATR 5/10/20 × multiplicadores 1.5/2/3 = 27. Warmup 3*periodo, misma Wilder/SMA, reinicio gap, latencia 1 min, barras completas, fallback BASE señal ausente. Reutiliza código A-fix1 byte exacto. No añadir búsqueda de regla inversa retrógrada: regresión signo permite orientación con pasado.
- Mismos 24262 registros desarrollo 2006–24 y 6449 fases test archivadas 2020–24. Etiquetas geométricas B0E 10/20/30/40, 20% adversidad, UP/DOWN dirección condicional, NONE/AMBIGUOUS exclusión métrica condicional y cobertura separada; hit elegido incluye NONE. C122 P50>=X secundario descriptivo, no selección ni reentrenamiento.
- Cada año externo y=2020…24: score para cada configuración en los 3 años previos y−3…y−1, cada año interno predicho por ajuste con todos los eventos anteriores a su corte y end<=cutoff. Validación interna archivada 2017–23, no incluir fase adicional de años test en score. 27 candidatos deben tener >=90% señal y >=100 fases válidas en cada año interno para ser elegibles. Brier condicional media por fase, promedio agrupado por número de fases de tres años. Selección mínimo Brier, empate <=1e-12 preferencia fija M5 10/3 luego orden determinista. Reajustar sólo ganador con datos cerrados antes de y; predecir sólo archivo y. No puntuar los 27 sobre el año externo para elegirlo; puede entrar como pasado para año posterior, lo que es cronológicamente válido pero no prospectivo global. Mismos atributos base fase/objetivo y signo ST, logística C1, peso fase, mismo entrenamiento y fallback. Selección de tipo de regla única, no elegir final mejor configuración ex post.
- Comparadores: moneda .25, BASE A exacta y M5 A fijo OOF exacto sobre misma muestra, SHA de A outputs, unir claves y Y/P50, paridad de estado para los tres marcos 10/3 y BASE <=1e-9 más paridad M5 si elegido. Panel 19 particiones SHA y B0E/CSV SHA verificados. Gate final: cobertura cada año >=90% y >=100 fases válidas cada año, para cada uno de tres controles reducción relativa Brier >=1%, LI IC95 emparejado >0, >=4/5 años favorables; todos simultáneos (intersección); 10000 réplicas 4 semanas circular por año. C122 condicionado, raw sign y log loss/acierto secundarios, no selección. Sin afirmar explotación, si NO_PASS no extender la cuadrícula; discutir C con características continuas como hipótesis diferente, no retocar B.
- Código `research/R17_4_B/optimizar_ST.py` commit 2f99d1115e259c508081fbf78740321f67efcd38 SHA d631c9c0bb8d9d6551538ecfdde5215b378f89ba1b7ad47eb30e02758838914d. Importa supertrend.py A-fix1 y ampliar_C122.py exactos. 5/5 pruebas propias locales (selección cronológica, empate, cobertura, pesos, pipeline sintético completo) y smoke técnico de las 27 sobre 100000 velas reconstruidas 2016–24, 334 puntos de muestreo, estados -1/0/1, paridad estándar. No performance real todavía. ZIP [R17_4_B_offline.zip](https://chatgpt.com/library?file_id=libfile_f5bcb1f718008191b4e4bbe970682937&account_id=personal) SHA 1371a7fce7588e143947790ac9cf65210d7ce3e56305a8333d9dd0f3a34b026e.
## Comando WSL
```bash
work="$HOME/auditoria_forex/R17_0"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
pack="/mnt/c/Users/manue/Downloads/R17_4_B_offline.zip"
offline="$work/R17_4_B_offline_$(date +%Y%m%d_%H%M%S)"
echo "1371a7fce7588e143947790ac9cf65210d7ce3e56305a8333d9dd0f3a34b026e  $pack" | sha256sum -c - &&
mkdir -p "$offline" &&
"$py" -m zipfile -e "$pack" "$offline" &&
(cd "$offline" && sha256sum -c SHA256SUMS.txt) &&
"$py" "$offline/optimizar_ST.py" --self-test &&
"$py" "$offline/optimizar_ST.py" \
  --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
  --labels "$datos/R17_3_B0E_20261222_001306/imagenes_RAW15_preapertura.npz" \
  --forecasts "$datos/R17_C122_20261221_235222/resultados/predicciones_OOF.csv.gz" \
  --prior "$datos/R17_4_A_fix1_20261222_160733" \
  --out "$datos/R17_4_B_$(date +%Y%m%d_%H%M%S)" --execute
```
Informe informe_R17_4_B.json, predicciones_ST_opt_OOF.npz, estados_ST_grid.npz privados. Se tarda más que A: 27 cálculos recursivos y selección interna. 
