#!/usr/bin/env bash
set -euo pipefail
datos="${1:?Falta directorio Datos}"
py="${2:?Falta Python}"
pkg="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
(cd "$pkg" && sha256sum -c SHA256SUMS.txt)
"$py" "$pkg/test_r19_2.py"
echo 'VERIFICACIÓN REAL DE ENTRADAS R19.2'
"$py" -u "$pkg/r19_2.py" --verify \
 --run "$datos/R19_1_resultados_20261229_210152" \
 --audit "$datos/R19_0_resultados_20261229_200338" \
 --r18-0 "$datos/R18_0_resultados_20261228_170431" \
 --r18-1 "$datos/R18_1_resultados_FIX01_20261228_214306" \
 --out "$datos/R19_2_PREP_$(date +%Y%m%d_%H%M%S)"
