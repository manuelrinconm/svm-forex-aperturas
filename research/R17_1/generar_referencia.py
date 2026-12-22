"""Derive compact private *historical* reference; do not alter GEOM_R50."""
import argparse,hashlib,json,sys
from pathlib import Path
from collections import defaultdict,deque
import numpy as np
import pandas as pd

H=(5,15,30,60)
T=np.array([10.,20.,30.,40.]); M=60_000_000_000
HASHES={
 "R16_14_A/resultados/perdidas_pareadas.csv":"fe50d14576909c9b198dc6dc552ac8ab2b132687e6a7deb7fc0ff2559754db87",
 "R09_1_tensores/muestras.csv":"c7e4b6c5b273b3e281c5ebfd07406c6c15764b14d418f7c36d5591e69aca70a1",
 "R12_2/tmp/t.npy":"30694def1b79eea2112b454e585b1fc70b72465657ada57f6ef633bc357212c4",
 "R12_2/tmp/b.npy":"607c880051ccadb112eaf349678faeb163599f92c309f3ac2056bec0008e5afa",
 "R16_AB/EURUSD_movimientos_A_B_2016_2024.csv":"971a31045f91c7a6fbe30447c47e535a89b112a185c7c607df133f0cb15dace9",
 "R09_distribucion/resultados/predicciones.csv":"a60ecfcb93b1ae9fdaeae552d0968109dbdf6d8efc91036a04c6474a4de15f42",
}

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def states(v):
    return (v[:,0,None]>=T).astype(int)+2*(v[:,1,None]>=T).astype(int)

def probs(v):
    return np.eye(4)[states(v)].mean(axis=0)

def main(root,out):
    for path,want in HASHES.items():
        if sha(root/path)!=want:raise ValueError("source hash: "+path)
    d=pd.read_csv(root/"R09_1_tensores/muestras.csv",nrows=11237,
                  usecols=["row_id","year","phase","start","end","duration","R","ATR_anchor"])
    t=np.load(root/"R12_2/tmp/t.npy",mmap_mode="r"); b=np.load(root/"R12_2/tmp/b.npy",mmap_mode="r")
    if len(d)!=11237 or t.shape!=(3367239,) or b.shape!=(3367239,4) or not d.year.between(2016,2024).all() or t[-1]>=pd.Timestamp("2025-01-01",tz="UTC").value:
        raise ValueError("historical cutoff")
    pred=pd.read_csv(root/"R09_distribucion/resultados/predicciones.csv").query('model=="HGB_C122"').set_index("row_id")
    if len(pred)!=6449 or not pred.index.is_unique:raise ValueError("OOF cohort")
    old=pd.read_csv(root/"R16_14_A/resultados/perdidas_pareadas.csv").set_index(["row_id","h"])
    truth=pd.read_csv(root/"R16_AB/EURUSD_movimientos_A_B_2016_2024.csv").set_index("id_fase").loc[d.row_id][["A_alza_pips","B_baja_pips"]].to_numpy()
    r50=pred.P50.reindex(d.row_id).to_numpy()
    N=len(d); hashes=np.empty(N,dtype="S64"); features=np.full((N,4,2),np.nan)
    orientation=np.full((N,4),-2,dtype=np.int8)
    uf=np.full((N,4,2,4,4),np.nan); uo=uf.copy()
    yf=np.full((N,4,4),-1,dtype=np.int8); yo=yf.copy()
    pending=np.zeros((N,4,4),bool)
    atr=d.ATR_anchor.to_numpy(); ranges=d.R.to_numpy()
    st=np.searchsorted(t,d.start); en=np.searchsorted(t,d.end)
    for i,row in enumerate(d.itertuples()):
        bb=b[st[i]:en[i]]
        if not np.array_equal(t[st[i]:en[i]],row.start+np.arange(row.duration)*M):raise ValueError("M1 continuity")
        hashes[i]=hashlib.sha256(np.asarray(bb,dtype="<i8",order="C").tobytes()).hexdigest().encode()
    maxerr=0.; seen=set()
    for j,h in enumerate(H):
        exact=defaultdict(lambda:deque(maxlen=252)); phase=defaultdict(lambda:deque(maxlen=252))
        F=np.full((N,2),np.nan)
        for i,row in enumerate(d.itertuples()):
            if row.duration<=h:continue
            bb=b[st[i]:en[i]]
            o=int(bb[0,0]); c=int(bb[h-1,3])
            a=(int(bb[:h,1].max())-o)/10; dn=(o-int(bb[:h,2].min()))/10; delta=(c-o)/10
            p=np.array([a,dn,delta])
            if not np.isfinite(atr[i]) or atr[i]<=0:raise ValueError("ATR")
            features[i,j]=[delta/atr[i],(a-dn)/(a+dn) if a+dn else 0]
            key=(row.phase,row.duration)
            pool=exact[key] if len(exact[key])>=30 else phase[row.phase]
            f=np.array([max(0,int(bb[h:,1].max())-c),max(0,c-int(bb[h:,2].min()))])/10
            if not np.allclose(np.maximum(f+[delta,-delta],p[:2]),truth[i],atol=1e-10,rtol=0):raise ValueError("label parity")
            orientation[i,j]=int(f[0]>f[1]) if f[0]!=f[1] else -1
            yf[i,j]=states(f[None,:])[0]; yo[i,j]=states(truth[i][None,:])[0]
            pending[i,j]=(p[:2,None]<T).all(axis=0)
            if row.year>=2020:
                if len(pool)<30:raise ValueError("reference history")
                ix=np.array(pool)
                if not (d.end.to_numpy()[ix]<=row.start).all():raise ValueError("lookahead")
                raw=F[ix]/atr[ix,None]
                scale=r50[i]/np.median(ranges[ix]/atr[ix])
                up=np.sort(raw*scale,axis=1)[:,::-1]
                for k,v in enumerate((up,up[:,::-1])):
                    uf[i,j,k]=probs(v); uo[i,j,k]=probs(np.maximum(v+[delta,-delta],p[:2]))
                q=uo[i,j].mean(axis=0); mask=pending[i,j]
                x=old.loc[(row.row_id,h)]
                if mask.sum()!=x.n_pending:raise ValueError("pending parity")
                if mask.any():
                    y=np.eye(4)[yo[i,j]]
                    joint=((q-y)**2).sum(1)[mask].mean()
                    loss=((q[:,1]-q[:,2]-y[:,1]+y[:,2])**2)[mask].mean()
                    maxerr=max(maxerr,abs(joint-x.SYM_joint),abs(loss-x.SYM_delta))
                seen.add((row.row_id,h))
            F[i]=f; exact[key].append(i); phase[row.phase].append(i)
    if len(seen)!=25264 or set(old.index)!=seen or maxerr>1e-12:raise ValueError("baseline parity")
    np.savez_compressed(out, row_id=d.row_id.to_numpy(), year=d.year.to_numpy(),
                        start=d.start.to_numpy(),end=d.end.to_numpy(),duration=d.duration.to_numpy(),
                        phase=d.phase.to_numpy(dtype="U8"), phase_sha=hashes,
                        prefix=features,orientation=orientation,future_y=yf,final_y=yo,pending=pending,
                        future_probs=uf,final_probs=uo)
    return {"phases":N,"emissions_oof":len(seen),"baseline_parity_max":maxerr,"reference_sha256":sha(out),
            "bytes":out.stat().st_size,"checkpoint_hashes":HASHES}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    print(json.dumps(main(a.root,a.out),indent=2))
