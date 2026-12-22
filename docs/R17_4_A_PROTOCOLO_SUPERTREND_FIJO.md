# R17.4-A — Referencia fija Supertrend preapertura (22-12-2026)
Manuel respondió «iniciemos» tras propuesta R17.4. Preparado primer experimento, sin ejecución de rendimiento real aún. Su objetivo es medir si el estado del Supertrend estándar contiene información direccional antes de apertura, antes de cualquier búsqueda de parámetros.

## Diseño cerrado A
- EURUSD BID M1 panel A4P provisional 2006–24. B0E congelado 24.262 fases, 11.237 archivadas 2016–24 y 6.449 fases test 2020–24. Etiquetas UP/DOWN/NONE/AMBIGUOUS 10/20/30/40 pips, excursión contraria ≤20% X hasta primer alcance. No usar 2025–26 (ya expuestos en otras etapas), HIST_TRAY ni imágenes. C122 no se reentrena; P50_2006 OOF congelado para análisis condicionado secundario.
- Control fijo ATR Wilder 10, multiplicador 3. M1/M5/M15, **único primario M5**, M1/M15 descriptivos no sustitutos ex post. Barras UTC completas, últimos cierres no posteriores a apertura menos 1 minuto (misma reserva B0E), exige frontera exacta; gap reinicia ATR y estado down inicial, 30 barras consecutivas warmup, ATR >0; sin forward-fill de precio. Ausencia señal = 0 y fallback exacto a baseline.
- Regla tradicional signo ST (acierto condicional sólo señal presente, descriptivo continuación/reversión). Modelo BASE logístico con one-hot fase y objetivo; ST mismo + signo (-1,0,+1), permite inversión de asociación. C=1, lbfgs, tolerancia 1e-8, 500 iter; peso total 1 por fase con alguna etiqueta válida en entrenamiento. No se usan futuras etiquetas para emisión/filtro; dirección P(UP|UP o DOWN) entrena/evalúa condicionalmente, no P(alcance). NONE/AMBIGUOUS no participan en dirección, NONE sí contabilizado como fallo en tasas elegidas sobre todos los casos determinados. Ambas predicciones causales se generan para todos los objetivos de las fases archivadas. Walk-forward anual creciente entrenamiento 2006–año anterior, end<=corte UTC; tratamiento igual de todas las metas. No optimización ni selección de arquitectura en A.
- Comparación principal M5 en todas las fases 2020–24 (no sólo C122; faltantes con fallback). Primario Brier de P(UP|válida) promedio de metas válidas por fase. vs moneda justa .25 y baseline fase/objetivo. Ambos deben mejorar ≥1% relativo, IC95% inferior positivo (bootstrap emparejado circular 4 semanas dentro de año, 10000 réplicas, seed173), ≥4/5 años favorables, >=100 fases válidas/año y cobertura de señal >=90% cada año. Ambos controles requeridos, prueba intersección; M1/M15 y C122 condicionada son descriptivos y no generan adopción/elección. C122 P50 >= X mismo filtro de D0; reportar dirección y acierto de lado elegido incluyendo NONE por objetivo. Log loss/acierto por fila secundarios. A negativa no prueba que otra configuración no funcione: B es hipótesis distinta preespecificada en propuesta, debe cerrarse protocolo de optimización anidada antes de correr y no optimizar sobre test. Si A positiva tampoco afirmar prospectividad.
- Verificación hashes panel reporte y sus 19 particiones con ampliar_C122.py original; paridad de continuidad y rango de las 24262 fases B0E, SHA B0E e134a158574892f4639e669bcafcb630b1d234c9baa457f781521bdab5361782; C122 OOF gzip SHA 638ed73e8cc978893a8134185ffea26d7e926ad2d037815efe3a4a18c837f279 y P50/quantiles con clave fase exacta, pinball cinco cuantiles 3.48682551224936. B0E ya verificó geometría archivada. Mantener originales.
- Código `research/R17_4_A/supertrend.py` commit b75b93f1fec05536ae38e9ec3b00fb34f55f50f3 SHA 1de2c65abc25599d5d31d91e9fa8eb0b043b7131f54591c570f8b976a469a43a; importa ampliar_C122.py byte idéntico `research/R17_C122/ampliar.py` SHA 7209d005a55703de0be3f56d1d424bfadb0463f3c97102e35f3bcda4ad36314d.
- 8/8 self-tests locales (incluye prueba sintética end-to-end, no predicción real); smoke técnico primeras 100000 M1 del cache reconstruido histórico 2016–24: M1/M5/M15 100000/20000/6666 barras, 99594/19594/6260 estados emitidos; no se consultaron etiquetas nuevas ni se midió eficacia.
- [R17_4_A_offline.zip](https://chatgpt.com/library?file_id=libfile_2bef506d230c81919caf6c930bfef205&account_id=personal) SHA 5b7329888ace434fce8f82198cd8f5a8c3cf3eb2eb24c3f9dbe5d01721bc4a81, 2 scripts y SHA256SUMS.txt. No necesita internet, GPU o instalación extra en r14. 
## Ejecución WSL
```bash
work="$HOME/auditoria_forex/R17_0"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
pack="/mnt/c/Users/manue/Downloads/R17_4_A_offline.zip"
offline="$work/R17_4_A_offline_$(date +%Y%m%d_%H%M%S)"
echo "5b7329888ace434fce8f82198cd8f5a8c3cf3eb2eb24c3f9dbe5d01721bc4a81  $pack" | sha256sum -c - &&
mkdir -p "$offline" &&
"$py" -m zipfile -e "$pack" "$offline" &&
(cd "$offline" && sha256sum -c SHA256SUMS.txt) &&
"$py" "$offline/supertrend.py" --self-test &&
"$py" "$offline/supertrend.py" \
 --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
 --labels "$datos/R17_3_B0E_20261222_001306/imagenes_RAW15_preapertura.npz" \
 --forecasts "$datos/R17_C122_20261221_235222/resultados/predicciones_OOF.csv.gz" \
 --out "$datos/R17_4_A_$(date +%Y%m%d_%H%M%S)" --execute
```
Recoger consola/informe_R17_4_A.json, predicciones_ST_OOF.npz y estados_ST.npz (privados, hashes); decidir B según protocolo nuevo antes de correr. A4P provisional, histórico exploratorio ya reutilizado, sin trading.


## Corrección técnica A-fix1 — 22-12-2026
Manuel ejecutó ZIP inicial: los tres hashes correctos, 8/8 self-tests WSL, bloqueo `ValueError: B0E archive` en verify_input antes de leer panel, ajustar modelos reales o generar resultados. Las métricas del self-test eran sintéticas, no resultado real. Error de implementación: fecha 2020–24 por sí sola no identifica las 6449 fases archivadas de B0E ampliado; el panel posee fases adicionales. La máscara correcta preexistente (usada por D0 y evaluate) es archived & 2020<=year<=2024. Se unifica en verificación/lectura CSV C122, test walk-forward, evaluación y exportación NPZ. La formación anual previa continúa incluyendo todas las fases disponibles con end<=cutoff como en protocolo; ni se añaden ni quitan casos según desenlace. El número exacto de adicionales lo imprimirá el script en WSL. Conserva los hashes de insumos, pinball, M5 primario y todos los parámetros/gates. Nuevo test sintético con filas adicionales verifica predicciones NaN fuera de archivo y dimensiones exactas NPZ; 9/9 self-tests locales. Original intacto. Código `research/R17_4_A/supertrend_fix1.py` commit 7168ebff3382199a068db22d5203e3bdd3ee890d, SHA dc4fa475c75cb127f9f4603a6e72bd2fe09ff98831a00f9520d6ddc42de74c31, [R17_4_A_fix1_offline.zip](https://chatgpt.com/library?file_id=libfile_59576d3a86788191b971a78e51fac139&account_id=personal) SHA 704e2ac86f00286f4a7736340436163a09ddbdf7961ca12af7867db7f86b984c. Repetir comando anterior sustituyendo pack=fichero fix1, SHA ZIP nuevo y offline/out con sufijo fix1. Dentro del ZIP script conserva nombre supertrend.py. Pendiente ejecución real, sin resultados ni acceso holdout.


## Resultado real A-fix1 — 22-12-2026
Fuente consola WSL recibida, [Texto pegado(20261222-211231).txt](https://chatgpt.com/library?file_id=libfile_a0a60043e2088191964d73fa7980b1f8&account_id=personal), SHA copia a94e7abb219e91f2801b09eb8d2dbd3719017793d1e6f9badbe105492da139e0. ZIP y miembros OK, 9/9 tests sintéticos; 6474 fases totales 2020–24/6449 archivadas/25 extra excluidas test, 24262/24262 paridad. Conteo barras M1 7115846, M5 1423142, M15 474360, señales disponibles total 24260/23897/23244. Cohorte 3203 fases dirección válida, 5632 filas válidas; filtro C122 3017 fases y 4622 filas válidas. Sin 2025+.

| Marco | Acierto signo desnudo | Acierto ST probabilístico | Brier ST | reducción % vs .25 | reducción % vs BASE |
|---|---:|---:|---:|---:|---:|
| M1 (descriptivo) |47.2834|50.9766|.2511055734|−.442229|+.256807|
| M5 (primario) |49.2785|50.8345|.2516588749|−.663550|+.037027|
| M15 (descriptivo) |49.8518|50.9766|.2518068466|−.722739|−.021750|

BASE .2517520914. M5 NO_PASS 2/8 (cobertura y muestra); vs .25 IC95 [−1.109365%,−.225049%], 1/5 años favorable; vs BASE IC [−.093426%,+.168523%], 2/5 años favorable. M1 vs BASE IC [+0.069423%,+.443331%], 5/5 positivos y efecto <1%, comparador peor que moneda; vs moneda IC [−.913607%,+.020097%], 1/5. No reclamar significancia general de contraste descriptivo ni seleccionar M1. Inversión retrospectiva signo M1 52.7166% sólo filas válidas; modelo probabilístico ya permite inversión. C122-gated Brier M1/M5/M15 .2509407748/.2515944456/.2517844422, acierto 51.4712/51.3414/51.5578%; BASE .2516924695 y acierto 51.5361%. Ninguno vence moneda. M5 40 pips, 121/866 =13.97% acierto lado elegido entre determinados seleccionados incl. NONE: no rentabilidad. No hay dirección robusta, no adoptar A. 
Ruta `/mnt/c/Estrategia SVM Quant/Datos/R17_4_A_fix1_20261222_160733`, predicciones_ST_OOF.npz SHA 145414d030e5a1c8aa1018e5193d5fa0422c0461fb39326466d934a9ffe66c94; estados_ST.npz SHA 6ce57fa48a5041b11e365af77b855a7f0959e9e7de977657f054cbcba4796018. Consola, NPZ no recibidos en nube. Siguiente B prevista en propuesta anterior: optimización anidada de grid 27, no elegir M1 por resultado. 
