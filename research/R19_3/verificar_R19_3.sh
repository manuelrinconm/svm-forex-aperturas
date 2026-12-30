#!/usr/bin/env bash
set -euo pipefail
datos="${1:?Directorio Datos}"
py="${2:?Python}"
pkg="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
(cd "$pkg" && sha256sum -c SHA256SUMS.txt)
"$py" "$pkg/test_r19_3.py"
source_dir="$("$py" - "$datos" <<'PY'
import hashlib,sys
from pathlib import Path
paths=[]
for p in Path(sys.argv[1]).glob('R19_2_resultados_*/informe_R19_2.json'):
    if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()=='07b4d771d00ad81da0ea7a05c1453b45661b2786dcb4d08433beab763ccfbd01':
        paths.append(p.parent)
if len(paths)!=1:sys.exit(f'Se esperaba una carpeta R19.2 autenticada, encontradas {len(paths)}')
print(paths[0])
PY
)"
echo "Resultados R19.2 autenticados en $source_dir"
"$py" -u "$pkg/r19_3.py" --verify \
 --source "$source_dir" \
 --run "$datos/R19_1_resultados_20261229_210152" \
 --audit "$datos/R19_0_resultados_20261229_200338" \
 --r18-0 "$datos/R18_0_resultados_20261228_170431" \
 --r18-1 "$datos/R18_1_resultados_FIX01_20261228_214306" \
 --out "$datos/R19_3_PREP_$(date +%Y%m%d_%H%M%S)"
