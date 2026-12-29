#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 3 ] || [ "$3" != R19.0_AUDIT_AUTHORIZED ]; then
  printf '%s\n' 'Uso: ejecutar_R19_0.sh DIRECTORIO_DATOS PYTHON R19.0_AUDIT_AUTHORIZED' >&2
  exit 2
fi
datos="$1"
py="$2"
pkg="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
(cd "$pkg" && sha256sum -c SHA256SUMS.txt)
for f in "$datos/R17_PANEL_PROVISIONAL_20261221_215111/informe_A4P.json" \
 "$datos/R17_C122_20261221_235222/dataset/C122_dataset.npz" \
 "$datos/R18_0_resultados_20261228_170431/PRE_1min.npz" \
 "$datos/R18_1_PREP_FIX01_20261228_212258/R18_1_PRE.npz" \
 "$datos/R18_1_resultados_FIX01_20261228_214306/predicciones_OOF.npz"; do
   if [ ! -f "$f" ]; then printf 'Falta: %s\n' "$f" >&2; exit 2; fi
done
"$py" "$pkg/test_R19_0.py"
"$py" "$pkg/preapertura_R18_0.py" --self-test
"$py" "$pkg/R18_0_verificar_C122.py" --self-test
out="$datos/R19_0_resultados_$(date +%Y%m%d_%H%M%S)"
scratch="$HOME/auditoria_forex/R19_0/temporales"
printf 'Salida prevista: %s\n' "$out"
"$py" -u "$pkg/auditar_R19_0.py" --audit --authorization "$3" \
 --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
 --r17 "$datos/R17_C122_20261221_235222" \
 --r18-0 "$datos/R18_0_resultados_20261228_170431" \
 --prepared "$datos/R18_1_PREP_FIX01_20261228_212258" \
 --r18-1 "$datos/R18_1_resultados_FIX01_20261228_214306" \
 --scratch "$scratch" --out "$out"
