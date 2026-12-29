#!/usr/bin/env bash
# Lanzador de la ejecución científica autorizada. No redefine los modelos.
set -euo pipefail
if [[ $# != 3 || "$3" != R18.1_TRAINING_AUTHORIZED ]]; then
    echo "Uso: bash ejecutar_FIX01.sh DATOS PYTHON R18.1_TRAINING_AUTHORIZED" >&2
    exit 2
fi
datos="$1"
py="$2"
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
(cd "$here" && sha256sum -c SHA256SUMS.txt)
prepared="$("$py" - "$datos" <<'PY'
import hashlib, json, sys
from pathlib import Path
import numpy as np
root=Path(sys.argv[1])
expected={
    "status":"PREPARED_NO_TRAINING",
    "source_years":[2006,2024],
    "scheduled":24785,
    "archive":6449,
    "prefix_cases":9,
    "training":False,
    "holdout_accessed":False,
    "script_sha256":"89982273ad05ed882acfdeacd5802e60501d79b014d45e98d288cb588896973e",
    "prepared_sha256":"f4d13bf5a935e3f2cbe87b78dbb119e144e6377489ee003b593c83488143c6b8",
    "ledger_sha256":"4b4214c51791f5fb5ec034a9975c0ac83d16ce28a9cb2baf55ab15193c6253f9",
}
def require(ok,msg):
    if not ok: raise SystemExit(msg)
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
hits=[]
for p in sorted(root.glob("R18_1_PREP_FIX01_*/informe_PREP.json")):
    r=json.loads(p.read_text())
    if all(r.get(k)==v for k,v in expected.items()):
        hits.append(p.parent)
require(len(hits)==1,"Debe existir exactamente un preparado FIX01 con las huellas autorizadas; encontrados: "+str(len(hits)))
p=hits[0]
require(sha(p/"R18_1_PRE.npz")==expected["prepared_sha256"],"SHA256 de NPZ no coincide")
require(sha(p/"agenda_PRE.csv.gz")==expected["ledger_sha256"],"SHA256 de agenda no coincide")
with np.load(p/"R18_1_PRE.npz",allow_pickle=False) as f:
    year,phase,ready,z,factor,archive=(f[k] for k in ("year","phase","ready","Z","F","archive"))
require(len(year)==24785 and len(archive)==6449 and np.array_equal(np.unique(year),np.arange(2006,2025)),"Universo incorrecto")
external=ready&(year>=2020)
require(external.sum()==6525,"Elegibilidad externa distinta")
fv=np.isfinite(factor); joint=fv&np.isfinite(z[:,0])
require((external&fv).sum()==6500 and (external&joint).sum()==6494,"Cobertura no coincide con recibo")
for yr in range(2020,2025):
    mask=external&(year==yr); n=int(mask.sum()); v=int((mask&fv).sum())
    require(n>0 and v/n>=.90,f"Falla cobertura anual {yr}: {v}/{n}")
    print(f"Cobertura F {yr}: {v}/{n} ({v/n:.2%})",file=sys.stderr)
for ph in ("TK","TK+LD","LD","LD+NY","NY"):
    mask=external&(phase==ph); n=int(mask.sum()); v=int((mask&fv).sum())
    require(n>0 and v/n>=.80,f"Falla cobertura fase {ph}: {v}/{n}")
    print(f"Cobertura F {ph}: {v}/{n} ({v/n:.2%})",file=sys.stderr)
print("Preparación autenticada:",p,file=sys.stderr)
print(p)
PY
)"
"$py" "$here/test_r18_1.py"
mkdir -p "$HOME/auditoria_forex/R18_1"
stamp="$(date +%Y%m%d_%H%M%S)"
"$py" -u "$here/r18_1.py" --execute --prepared "$prepared" \
    --out "$datos/R18_1_resultados_FIX01_$stamp" \
    --authorization R18.1_TRAINING_AUTHORIZED 2>&1 | tee "$HOME/auditoria_forex/R18_1/entrenamiento_FIX01_$stamp.log"
