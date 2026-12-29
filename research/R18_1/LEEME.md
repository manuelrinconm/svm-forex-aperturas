# R18.1 — Preparación offline para Ubuntu WSL
Estado: protocolo listo y pruebas sintéticas; todavía no hay nuevas predicciones ni entrenamiento real. Consulta PROTOCOLO_R18_1.md y R18_0_RESULTADOS.md. Los tres módulos R18.0 se copian byte por byte. No se solicita internet ni GitHub desde el equipo WSL. Requiere numpy, pandas, scipy y sklearn 1.8.0, entorno r14. La preparación puede tardar varios minutos (19 particiones y 18 reconstrucciones de prefijo); imprime avances. No borrar archivos R17/R18.0.

Descarga el ZIP en C:\Users\manue\Downloads. Verifica primero el SHA externo comunicado en el chat. Después:
```bash
work="$HOME/auditoria_forex/R18_1"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
pack="/mnt/c/Users/manue/Downloads/R18_1_offline.zip"
offline="$work/paquete_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$offline" &&
"$py" -m zipfile -e "$pack" "$offline" &&
(cd "$offline" && sha256sum -c SHA256SUMS.txt) &&
"$py" "$offline/test_r18_1.py" &&
"$py" "$offline/r18_1.py" --prepare \
  --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
  --r17 "$datos/R17_C122_20261221_235222" \
  --r18-0 "$datos/R18_0_resultados_20261228_170431" \
  --out "$datos/R18_1_PREP_$(date +%Y%m%d_%H%M%S)"
```
Salida esperada si no hay discrepancias: PREPARED_NO_TRAINING en informe_PREP.json. Remitir sólo ese JSON o consola; el NPZ y la agenda permanecen en el equipo. Si se produce error o no existe el JSON final, detener. Las 12 pruebas automatizadas usan números y paneles **artificiales**; el ajuste sintético no es un resultado financiero. La preparación real no entrena ni genera nuevos pronósticos, sólo prepara las entradas, verifica alineación, cobertura y prefijos. El modo --execute no debe utilizarse hasta la autorización humana posterior explícita, revisión del informe de preparación y fijación de sus huellas. No acceder a 2025–2026 en ningún modo.
