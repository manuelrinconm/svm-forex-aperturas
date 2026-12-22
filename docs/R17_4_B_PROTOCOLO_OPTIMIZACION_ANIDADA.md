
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


## Resultado real — 22-12-2026
Consola [Texto pegado(20261222-212230).txt](https://chatgpt.com/library?file_id=libfile_36167e74d2e481918f40015615670f30&account_id=personal), SHA 4f36ac9c284b82fbd69048e8315a1235d5a1ee24a49f1dc3e9dc7b6e91c717b1; ZIP y miembros OK, 5/5 self-tests sintéticos, paridad A y panel, 6449 archivo, 3203 fases dirección válida y 5632 filas. 27 configuraciones; 24 elegibles por cobertura en cada fold. Elección causal 2020,2021 M1 ATR10×2; 2022,2023 M1 ATR20×2; 2024 M1 ATR10×1.5. Cobertura señal 99.84–100%. Brier ST .25073825264993693 vs BASE .2517520914043447, acierto 51.331676% vs 50.852273%; score raw signo 46.57315% (inversión retrospectiva 53.42685%, no predicción validada). 
- vs moneda .25: reducción −.295301%, IC95 [−.802049%,+.206166%], 1/5 años favorable.
- vs BASE: +.402713%, IC [+ .081664%,+.716650%], 4/5 años.
- vs fijo A M5: +.365821%, IC [+.026407%,+.699481%], 4/5 años.
- C122 secundaria: 3017 fases/4622 filas, Brier .2505608019, acierto 51.14669% (BASE 51.53613%), vs moneda −.224321% IC cruza 0; vs BASE +.449623% IC [+ .122195%,+.766434%], 4/5. 40 pips 115/866 acierto elegido 13.2794% incl NONE, no rentabilidad.
- NO_PASS 6/11 gates (muestra, cobertura, IC/4 años vs BASE y A; no 1% ni mejora frente moneda). No retocar cuadrícula ni afirmar señal robusta. 
Ruta `/mnt/c/Estrategia SVM Quant/Datos/R17_4_B_20261222_161734`; predicciones_ST_opt_OOF.npz SHA bbb071ba3f4b875e2e2775f15848975b343d5a96e2e3da96191d7ce21f0d02c2; estados_ST_grid.npz SHA 5ae557fd31be1b7573401fde342e2247deb12f148ecef3a7c3c45b829c1056f0. NPZ no recibidos nube, hashes reportados. C siguiente: congelar elección B por año y contrastar 7 features continuas preapertura contra mismo B; no ajuste de parámetros ni nuevo ranking.
