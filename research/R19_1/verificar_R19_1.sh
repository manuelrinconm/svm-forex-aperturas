#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 2 ]; then echo "Uso: verificar_R19_1.sh DATOS PYTHON" >&2; exit 2; fi
datos="$1"
py="$2"
pkg="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
(cd "$pkg" && sha256sum -c SHA256SUMS.txt)
"$py" "$pkg/test_r19_1.py"
"$py" -u "$pkg/r19_1.py" --verify \
 --audit "$datos/R19_0_resultados_20261229_200338" \
 --r18-0 "$datos/R18_0_resultados_20261228_170431" \
 --r18-1 "$datos/R18_1_resultados_FIX01_20261228_214306" \
 --out "$datos/R19_1_PREP_$(date +%Y%m%d_%H%M%S)"
