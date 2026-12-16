"""Compare the two JSON summaries from the isolated v3 CI jobs.
This script needs only summaries, never raw prices. No market access.
"""
import json
import sys
from pathlib import Path

def main():
    if len(sys.argv)!=3:raise SystemExit("Uso: comparar_escala.py replica1.json replica2.json")
    a,b=[json.loads(Path(p).read_text()) for p in sys.argv[1:]]
    exclude={"segundos_generar","segundos_publicar","segundos_releer","maxrss_publicacion_kib_linux","maxrss_total_kib_linux"}
    assert a["solo_artificial"] and b["solo_artificial"]
    assert a["temporal_eliminado"] and b["temporal_eliminado"]
    assert a["filas_entrada"]==b["filas_entrada"]==1501920
    assert len(a["salidas"])==len(b["salidas"])==28
    assert {k:v for k,v in a.items() if k not in exclude}=={k:v for k,v in b.items() if k not in exclude},"Réplicas no idénticas"
    print(json.dumps(dict(iguales=True,revision=a["revision"],manifest_sha256=a["manifest_sha256"],
        resultado_id=a["resultado_id"],conteos=a["filas_releidas"],archivos=len(a["salidas"]),
        variacion_operativa=[{k:r[k] for k in sorted(exclude)} for r in (a,b)]),indent=2,sort_keys=True))
if __name__=="__main__":main()
