
# R17.4-C — Supertrend inteligente: características continuas
22-12-2026. B final NO_PASS, mejora pequeña vs BASE y A pero no azar ([B resultado](R17_4_B_PROTOCOLO_OPTIMIZACION_ANIDADA.md)). C es hipótesis prevista distinta; no modificar grid ni optimizar hiperparámetros. Protocolo fijado antes de ejecutar en datos reales. 
- Usar exactamente la configuración seleccionada por B dentro del pasado para cada año externo, leyendo artefactos B por SHA y claves. No fijar M1 ex post para todos ni reoptimizar. Cada ajuste C del año usa esa configuración para reconstruir atributos en todo pasado cerrado del año, y test archivo de ese año. Repetición B signo y BASE con paridad 1e-9, mismo panel y máscara; estados de configuraciones seleccionadas íntegros iguales a grid B.
- 7 columnas continuas preespecificadas: (C−banda ST)/ATR, pendiente (banda_t−banda_prev)/ATR si mismo signo y cero en cambio, log(1+edad) (edad desde primer estado emitido o último giro), signo×log edad, proporción de cambios de signo en 20 transiciones cerradas, signo×proporción cambios, log(ATR en pips). Con signo y base categórica fase/objetivo, modelo logístico C=1 idéntico; no nuevas arquitecturas. ATR Wilder/SMA y 3*periodo calentamiento, gap reinicia; estricta frontera última barra completa <= apertura−1 min (misma A/B); exigir 21 estados emitidos consecutivos para ventana de 20 transiciones. Características estandarizadas por fases completas de train cronológico exclusivamente, desviación cero=1, clip ±8, ausentes transformados a cero en train; en test fallback exacto B signo si incompletas, sin descarte retrospectivo. Sin signo futuro.
- 24262 fases, 6449 archivo 2020–24; mismas 4 metas X y adversidad máxima .2X hasta primer alcance, dirección condicional UP/DOWN. C122 P50>=X descriptivo secundario sin ser feature ni reentrenamiento. HIST_TRAY no se incluye. Todos los pronósticos sobre misma muestra, Brier condicional media por fase; comparadores BASE, moneda .25, B signo exacto. Gate para cada control ≥1% reducción, límite inferior IC95>0, 4/5 años positivos; requiere cobertura de las 7 features ≥90% cada año y ≥100 fases válidas/año. Bootstrap 10000, por año bloques 4 semanas. Todos los criterios simultáneos, no se explora selección ex post. 2020–24 reutilizado sólo exploratorio, sin 2025–26 ni trading. Si falla C, no retocar features; considerar D multitemporal como hipótesis separada acordada; no asumir éxito.
- Código `research/R17_4_C/inteligente_ST.py` commit 6ca10be4a969422a64cf5abac8244de292401135 SHA b4e94d6a58e67dd3ab47eda7a86178dc9ecfc3abb4476914504bcd631dfb47c0. Importa A-fix1 y ampliar_C122 exactos. 5/5 pruebas locales, causalidad por prefijo, gaps, latencia, edad/giro, escala train y pipeline sintético fallback; smoke de extracción de tres configuraciones B en primeras 100000 velas reconstruidas, 334 puntos muestreados, 320 completas por config, paridad signo; ninguna nueva medición predictiva real. [R17_4_C_offline.zip](https://chatgpt.com/library?file_id=libfile_302ddbd7702c8191832278d38255fcda&account_id=personal), SHA 7b5db41b9cc0626dfc4566565d6a208d72636b286fceeb133466f50b93d014ba.
## Ejecución
```bash
work="$HOME/auditoria_forex/R17_0"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
pack="/mnt/c/Users/manue/Downloads/R17_4_C_offline.zip"
offline="$work/R17_4_C_offline_$(date +%Y%m%d_%H%M%S)"
echo "7b5db41b9cc0626dfc4566565d6a208d72636b286fceeb133466f50b93d014ba  $pack" | sha256sum -c - &&
mkdir -p "$offline" &&
"$py" -m zipfile -e "$pack" "$offline" &&
(cd "$offline" && sha256sum -c SHA256SUMS.txt) &&
"$py" "$offline/inteligente_ST.py" --self-test &&
"$py" "$offline/inteligente_ST.py" \
 --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
 --labels "$datos/R17_3_B0E_20261222_001306/imagenes_RAW15_preapertura.npz" \
 --forecasts "$datos/R17_C122_20261221_235222/resultados/predicciones_OOF.csv.gz" \
 --prior "$datos/R17_4_B_20261222_161734" \
 --out "$datos/R17_4_C_$(date +%Y%m%d_%H%M%S)" --execute
```
Pendiente informe_R17_4_C.json, predicciones_ST_int_OOF.npz y features_ST_int.npz con hashes; no publicar data privada.
