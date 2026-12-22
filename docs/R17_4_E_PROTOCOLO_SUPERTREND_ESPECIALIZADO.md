# R17.4-E — Supertrend especializado por apertura (22-12-2026)
Manuel propuso optimizar individualmente cada apertura/sesión o traslape y predecir alcista/bajista; ratificó «probemos». Contraste separado y acotado del cierre A–D (que permanece NO_PASS), antes de R17.5-A posapertura. Protocolo congelado sin resultado histórico nuevo.

## Objetivos y muestra
- Cinco fases exclusivas TK, TK+LD, LD, LD+NY, NY ya fijadas en B0E. Reusar exactamente sus 24262 fases 2006–24; test 6449 archivadas 2020–24, excluidas 25 extra del test; 2025–26 no se acceden. Releer panel A4P por SHA de particiones y validar continuidad M1 BID y rango R de cada fase contra B0E. Dato provisional de zona horaria como antes.
- Dos objetivos coprimarios distintos del CLEAN de A–D: CLOSE = signo(cierre final − apertura inicial); DOMINANT = signo((máximo − apertura) − (apertura − mínimo)). Predecir al inicio de la fase. Empates exactos en puntos de cotización quedan fuera de fit, validación y Brier de ese objetivo, pero se emite para todas fases y reportan empates. No presuponer que dominante implica limpio ni cerrar por encima implica alcanzar un objetivo. R16.12/13 ya estudiaron dominancia con otros indicadores y controles: la hipótesis distinta es especializar selección ST por fase, no reclamar novedad de la etiqueta. La comparación A–D (CLEAN condicional) no es directa.
- Reutilizar estados de los 27 ST de B por SHA exactos (ATR 5/10/20 × multiplicador 1.5/2/3 × M1/M5/M15, fijo M5 10×3 primero para desempate y resto orden B), claves y grid, último cierre <= O−1 minuto, reset gaps y warmup original. No reconstruir ni ampliar grid; no usar valores de fases futuras como features. Reusar sólo estado ST signo, no optimizar otras características. Por tarea y año, inner OOF tres años archivados anteriores 2017–19 para 2020 y desplazando ventana. Cada ajuste utiliza sólo fases anteriores incl. 2006–19 y end <= inicio del año, etiquetas ya cerradas. Selección Brier por tarea, fase o global según modelo. Requerir mínimo 100 casos no empate por fase/año en validación y >=90% disponibilidad de signo; selección global elegible en las cinco fases. Empate de pérdida <=1e-12 preferir orden B. Sin candidato válido, abortar (no bajar gates).
- COIN equiprobable; PHASE_PRIOR frecuencia UP de train por fase (.5 suavizado); POOLED logit L2 C=1 con one-hot fase y signo, un único grid seleccionado por score global; PHASE_SHARED cinco logit L2 C=1 (cada fase), pero una configuración común seleccionada por Brier agregado de estos mismos cinco modelos; SPECIALIZED cinco logit idénticos con configuración individual por fase, seleccionada usando sólo inner OOF de esa fase. Grupos de conteos equivalentes a ajuste logístico por fila, demostrado sintéticamente. Fallback exacto PHASE_PRIOR ante estado 0 en cada candidato, emitir en todo test. No usar C122 como feature ni reentrenar. Distinción PHASE_SHARED vs SPECIALIZED aísla elección de parámetros sin confundir con calibración independiente.
- Brier primario por fase (cada observación es una fase, sin multiplicación por objetivos); accuracy por fila, logloss y resultados por fase/año descriptivos. Ocho contrastes coprimarios (2 tareas x 4 controles), reducción relativa SPECIALIZED vs cada control >=1%, límite inferior IC simultáneo>0 (Bonferroni 99.375% marginal para familia 95%, 20000 bootstrap pareados, estratificado por año en bloques circulares 4 semanas), 4/5 años favorables. >=90% cobertura de signo y >=100 no empates por fase/año de test. Estado por tarea; sólo una tarea que cumpla TODOS sus gates podrá declararse EXPLORATORY_PASS para esa tarea; no elegir fases favorables ex post ni adoptar automáticamente. Accuracy de COIN es expectativa 50% (Brier .25). Otros modelos umbral >=.5 UP. Resultado global EXPLORATORY_PASS si al menos una tarea pasa con multiplicidad controlada.
- C122 P50>=X sólo filtro descriptivo fijo para contrastar lado pronosticado por las dos tareas contra las etiquetas CLEAN B0E para 10/20/30/40; denominador todos los seleccionados conocidos incl. NONE, AMBIGUOUS excluidos y contados por diferencia; acierto condicionado a UP/DOWN separado. No optimizar con este diagnóstico, no evaluar retornos. HIST_TRAY pausado. No trading, adquisición, datos 2025–26 ni afirmación prospectiva. Archivo 2020–24 reutilizado; incluso un PASS exige nueva muestra genuina. Si NO_PASS no agregar grid ni retocar; reconsiderar R17.5-A con restricciones vigentes.

## Evidencia técnica
Código `research/R17_4_E/especializar_ST.py`, commit 9f5020e191b82c7bb6b64ca349665f0fea84e0a6 SHA 9bf76eddf142c0cf9f4bc0f1718ec7f21f889ba4b16283d15337109bd6198ba7. Importa C/A-fix1/ampliar_C122 por SHA. 7/7 tests sintéticos locales (etiquetas y huecos, ties/fallback, selección pasada, logit ponderado equivalente, no futuro, pipeline/informes, IC) y smoke sintético grid completo 27 PASS. No evaluación real nueva aquí. [R17_4_E_offline.zip](https://chatgpt.com/library?file_id=libfile_21c1e480d2a081918cef2b28e2c298e8&account_id=personal), SHA 2cff0d92cf14adae0a998b1b23541a9b9d9650be5354675b4c626e7eb0fbcc57.

## WSL sin conexión
```bash
work="$HOME/auditoria_forex/R17_0"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
pack="/mnt/c/Users/manue/Downloads/R17_4_E_offline.zip"
offline="$work/R17_4_E_offline_$(date +%Y%m%d_%H%M%S)"
echo "2cff0d92cf14adae0a998b1b23541a9b9d9650be5354675b4c626e7eb0fbcc57  $pack" | sha256sum -c - &&
mkdir -p "$offline" &&
"$py" -m zipfile -e "$pack" "$offline" &&
(cd "$offline" && sha256sum -c SHA256SUMS.txt) &&
"$py" "$offline/especializar_ST.py" --self-test &&
"$py" "$offline/especializar_ST.py" \
 --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
 --labels "$datos/R17_3_B0E_20261222_001306/imagenes_RAW15_preapertura.npz" \
 --forecasts "$datos/R17_C122_20261221_235222/resultados/predicciones_OOF.csv.gz" \
 --prior-b "$datos/R17_4_B_20261222_161734" \
 --out "$datos/R17_4_E_$(date +%Y%m%d_%H%M%S)" --execute
```
Pendiente informe_R17_4_E.json y predicciones_fases_OOF.npz, resultado por tarea/fase, hashes. No publicar datos privados.
