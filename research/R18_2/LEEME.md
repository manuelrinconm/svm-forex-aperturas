# R18.2 — WSL (preparación)
No instalar dependencias ni repetir histórico. Usar entorno r14 y rutas ya autenticadas:
```bash
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
prep="$datos/R18_1_PREP_FIX01_20261228_212258"
r181="$datos/R18_1_resultados_FIX01_20261228_214306"
```
Verificar SHA externo del ZIP comunicado antes de extraer, luego SHA256SUMS.txt y ejecutar test_r18_2.py. Para verificar entradas existentes exclusivamente: `"$py" r18_2.py --verify --prepared "$prep" --r18-1 "$r181"`. No genera nuevas predicciones ni calibración. El modo --execute requiere autorización posterior y una salida nueva; no ejecutar hasta permiso. Si falla una comprobación, detener. Los artefactos por fila quedan siempre en Ubuntu.
