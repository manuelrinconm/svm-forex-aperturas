# R18.1 — Ejecución offline FIX01
La preparación real corregida completó sus controles. El usuario autorizó el ajuste posterior. El protocolo científico congelado PROTOCOLO_R18_1.md conserva su redacción histórica; FIX01_RESULTADOS_PREP.md registra la autorización posterior, las huellas y el alcance. No repetir preparación. Los 13 tests son sintéticos. Requiere numpy, pandas, scipy, sklearn 1.8.0 (entorno r14 de WSL).

Descargar R18_1_FIX01_offline.zip en C:\Users\manue\Downloads. Verificar el SHA256 externo comunicado en el chat antes de extraer. Luego:
```bash
work="$HOME/auditoria_forex/R18_1"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
pack="/mnt/c/Users/manue/Downloads/R18_1_FIX01_offline.zip"
offline="$work/FIX01_congelado_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$offline" &&
"$py" -m zipfile -e "$pack" "$offline" &&
bash "$offline/ejecutar_FIX01.sh" "$datos" "$py" R18.1_TRAINING_AUTHORIZED
```
El lanzador coteja el manifiesto, selecciona exactamente el preparado de huella aprobada, valida cobertura de F anual y por fase, pasa 13 pruebas y arranca los nueve cortes. No lee panel ni datos reservados. Primero 2016–19 (potencia 2017–19), luego 2020–24. Puede tardar; la consola informa el cierre de cada corte. Si falla un control, detener y comunicar el error. No cambiar datos, parámetros ni umbrales; no reiniciar automáticamente. Comparación retrospectiva, reloj provisional, C122 original intacto. Enviar sólo consola, potencia_PRE_EXTERNA.json e informe_R18_1.json; restantes artefactos quedan en WSL.
