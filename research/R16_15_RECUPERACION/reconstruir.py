"""Recovery only: fixed historical C03 source/receipts and R09-D1 replica; never C."""
import argparse, hashlib, json, zipfile, shutil, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd
def sha(p): return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def check(p,h):
    if sha(p)!=h: raise ValueError(f'Hash mismatch {p}')
    return p
def fromzip(path, member, dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(path) as z: dest.write_bytes(z.read(member))
    return dest
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--sources',type=Path,required=True)
    ap.add_argument('--recovered',type=Path,required=True)
    ap.add_argument('--a',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(); out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    r05=a.sources/'R05_XGBoost_amplitud_sesiones_2016_2024.zip'
    r09=a.recovered/'R09_1_tensores_M15_2016_2026.zip'
    code=out/'c03';code.mkdir()
    with zipfile.ZipFile(r05) as z:
        prefix='R05_amplitud_sesion/'
        manifest={name.removeprefix('./'):dig for dig,name in (l.split(maxsplit=1) for l in z.read(prefix+'SHA256SUMS').decode().splitlines())}
        for n in ['c03/lector_c03.py','c03/manifest_entrada.json','c03/cuarentena_fija.json','recibos.json']:
            f=fromzip(r05,prefix+n,out/n);check(f,manifest[n])
    sys.path.insert(0,str(code));from lector_c03 import load
    m=json.loads((code/'manifest_entrada.json').read_text());q=json.loads((code/'cuarentena_fija.json').read_text())
    expected=json.loads((out/'recibos.json').read_text())
    parts=[]; receipts=[]
    for y in range(2016,2025):
        t,b,r=load(a.sources,y,m,q)
        assert r==expected[y-2016],(y,'receipt mismatch')
        assert t.dtype==np.int64 and b.dtype==np.int64
        parts.append((t,b));receipts.append(r);print('C03 exact receipt',y,r['valid'],flush=True)
    t=np.concatenate([p[0] for p in parts]);b=np.concatenate([p[1] for p in parts]);del parts
    assert len(t)==len(b)==3367239 and b.shape==(len(t),4) and (np.diff(t)>0).all() and t[-1]<pd.Timestamp('2025-01-01',tz='UTC').value
    tmp=out/'R12_2/tmp';tmp.mkdir(parents=True);np.save(tmp/'t.npy',t);np.save(tmp/'b.npy',b)
    r09root=out/'R09_1_tensores';r09root.mkdir()
    for n,h in {'muestras.csv':'c7e4b6c5b273b3e281c5ebfd07406c6c15764b14d418f7c36d5591e69aca70a1','contexto.npz':'e45778e6c70c51786344efb7f32080eafa725e27795fe846692623dce3b328e4'}.items():
        check(fromzip(r09,'R09_1_tensores/'+n,r09root/n),h)
    d=pd.read_csv(r09root/'muestras.csv',nrows=11237)
    assert len(d)==11237 and d.year.between(2016,2024).all()
    target=out/'R16_AB/EURUSD_movimientos_A_B_2016_2024.csv';target.parent.mkdir()
    shutil.copyfile(a.recovered/target.name,target);check(target,'971a31045f91c7a6fbe30447c47e535a89b112a185c7c607df133f0cb15dace9')
    truth=pd.read_csv(target).set_index('id_fase').loc[d.row_id][['A_alza_pips','B_baja_pips']].to_numpy()
    for i,(lo,hi) in enumerate(zip(np.searchsorted(t,d.start),np.searchsorted(t,d.end))):
        assert np.array_equal(t[lo:hi],d.start.iat[i]+np.arange(d.duration.iat[i])*60000000000)
        v=b[lo:hi];o=v[0,0];np.testing.assert_allclose([(v[:,1].max()-o)/10,(o-v[:,2].min())/10],truth[i],atol=1e-10,rtol=0)
    print('Cohort parity:',len(d),'phases',flush=True)
    check(fromzip(a.a,'R16_14_A/resultados/perdidas_pareadas.csv',out/'R16_14_A/resultados/perdidas_pareadas.csv'),'fe50d14576909c9b198dc6dc552ac8ab2b132687e6a7deb7fc0ff2559754db87')
    # Historical literal prefix for original D1; no 2025/26 rows entering program.
    train=out/'R09_1_historico';train.mkdir()
    with (r09root/'muestras.csv').open('rb') as src,(train/'muestras.csv').open('wb') as dst:
        for _ in range(11238): dst.write(src.readline())
    with np.load(r09root/'contexto.npz',allow_pickle=False) as z:
        assert np.array_equal(z['row_id'][:11237],d.row_id)
        np.savez_compressed(train/'contexto.npz',x=z['x'][:11237],c122=z['c122'][:11237],row_id=z['row_id'][:11237],features=z['features'],c122_features=z['c122_features'])
    script=check(a.sources/'entrenar_distribucion.py','bd758f0f04f90ece40349308a547363bcf725a23e2ba0ef3c751f33597d01706')
    pred=out/'R09_distribucion/resultados';subprocess.run([sys.executable,'-u',str(script),'--datos',str(train),'--out',str(pred)],check=True)
    r=dict(receipts=receipts,phase_parity=len(d),bar_count=len(t),hashes={str(p.relative_to(out)):sha(p) for p in [tmp/'t.npy',tmp/'b.npy',pred/'predicciones.csv']},prediction_exact=sha(pred/'predicciones.csv')=='a60ecfcb93b1ae9fdaeae552d0968109dbdf6d8efc91036a04c6474a4de15f42')
    (out/'recovery_receipt.json').write_text(json.dumps(r,indent=2));print(json.dumps(r),flush=True)
if __name__=='__main__':main()
