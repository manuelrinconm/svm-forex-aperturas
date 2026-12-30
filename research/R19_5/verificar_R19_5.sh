#!/usr/bin/env bash
set -euo pipefail
datos="${1:?Directorio Datos}"
py="${2:?Python}"
pkg="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
(cd "$pkg" && sha256sum -c SHA256SUMS.txt)
"$py" "$pkg/test_r19_5.py"
"$py" -u "$pkg/r19_5.py" --verify \
 --audit "$datos/R19_0_resultados_20261229_200338" \
 --run "$datos/R19_1_resultados_20261229_210152" \
 --source "$datos/R19_2_resultados_20261229_211729" \
 --r19-3 "$datos/R19_3_resultados_20261229_213316" \
 --r19-4 "$datos/R19_4_resultados_20261229_215514" \
 --r18-0 "$datos/R18_0_resultados_20261228_170431" \
 --r18-1 "$datos/R18_1_resultados_FIX01_20261228_214306" \
 --out "$datos/R19_5_PREP_$(date +%Y%m%d_%H%M%S)"
