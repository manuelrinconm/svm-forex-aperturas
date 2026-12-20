"""R16.1. Descriptive analysis only; no fitting, no frozen model changes."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import argparse,sys
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'R15_1'))
from investigar_geometria import check,M
H=(0,5,15,30,60)
SIG=('retorno','desequilibrio','posicion','ultimo5','eficiencia','cuerpos')
def ratio(x,y):return x/y if y else 0.
def asym(u,d):return (u-d)/(u+d) if u+d else np.nan
def context(q,h,atr):
    if not h:return np.zeros(3),np.full(6,np.nan)
    z=(q[:h]-q[0,0])/10
    c=z[-1,3];u=z[:,1].max();d=-z[:,2].min()
    way=np.abs(np.diff(np.r_[0,z[:,3]])).sum();body=z[:,3]-z[:,0]
    sig=[c/atr,ratio(u-d,u+d),ratio(2*c+d-u,u+d),(c-(0 if h==5 else z[-6,3]))/atr,ratio(c,way),ratio(body.sum(),np.abs(body).sum())]
    return np.array([u,d,c]),np.array(sig)
def obs(q,h,atr):
    p,x=context(q,h,atr);u,d,c=p
    # Integer ticks prevent false dominance or false extension at exact ties.
    o=int(q[0,0]);cc=int(q[h-1,3]) if h else o
    ut=int(q[:h,1].max())-o if h else 0
    dt=o-int(q[:h,2].min()) if h else 0
    fut=max(0,int(q[h:,1].max())-cc);fdt=max(0,cc-int(q[h:,2].min()))
    U_tick=max(ut,cc-o+fut);D_tick=max(dt,o-cc+fdt)
    assert U_tick==int(q[:,1].max())-o and D_tick==o-int(q[:,2].min())
    fu,fd,U,D,eu,ed=np.array([fut,fdt,U_tick,D_tick,U_tick-ut,D_tick-dt])/10
    return [u,d,c,fu,fd,U,D,eu,ed,asym(fut,fdt),asym(U_tick-ut,D_tick-dt),asym(U_tick,D_tick),*x]
def smoke():
    a=np.array([[1000,1004,998,1002],[1002,1008,1001,1006],[1006,1007,1003,1004],[1004,1012,1003,1009],[1009,1015,1006,1010],[1010,1012,990,998],[998,1004,980,984]])
    x=obs(a,5,3);r=obs(2000-a[:,[0,2,1,3]],5,3)
    np.testing.assert_allclose(np.array(x)[[0,1,3,4,5,6,7,8]],np.array(r)[[1,0,4,3,6,5,8,7]])
    np.testing.assert_allclose(x[9:],-np.asarray(r[9:]),equal_nan=True)
    for h in (0,5):
        p,v=context(a,h,3);pp,vv=context(a[:h] if h else a[:1],h,3)
        np.testing.assert_array_equal(p,pp);np.testing.assert_array_equal(v,vv)
    assert np.isnan(obs(np.ones((7,4),int)*1000,5,3)[9:12]).all()
    print('Sintéticas reflexión, constancia, prefijo y proyección PASS',flush=True)
def boot(g):
    rng=np.random.default_rng(137);sums=np.zeros((5000,2))
    for _,z in g.groupby('year'):
        w=((z.start.to_numpy()+3*1440*M)//(7*1440*M)).astype(int);w-=w.min();n=w.max()+1
        a=np.zeros((n,2));np.add.at(a,w,np.c_[z.score,np.ones(len(z))])
        k=(rng.integers(n,size=(5000,(n+3)//4,1))+np.arange(4))%n
        sums+=a[k.reshape(5000,-1)[:,:n]].sum(1)
    return np.quantile(sums[:,0]/sums[:,1],[.025,.975,.05/48,1-.05/48])
def stats(g):
    out=dict(n=len(g),FU=g.FU.mean(),FD=g.FD.mean(),EU=g.EU.mean(),ED=g.ED.mean(),R=g.R.mean(),known_R=g.known_R.mean(),known_share=(g.known_R/g.R).mean(),U_final_known=np.isclose(g.EU,0,atol=1e-10).mean(),D_final_known=np.isclose(g.ED,0,atol=1e-10).mean())
    for label in ('AF','AE','AT'):
        d=g[label];v=d.dropna()
        out.update({label+'_median_abs':v.abs().median(),label+'_strong':(v.abs()>=.5).mean(),label+'_up':(v>0).mean(),label+'_tie':np.isclose(v,0,atol=1e-12).mean(),label+'_undefined':int(d.isna().sum())})
    return out
def correlation(g,x,y):
    v=g[[x,y]].dropna()
    return spearmanr(v[x],v[y]).statistic if len(v)>2 and v[x].nunique()>1 and v[y].nunique()>1 else np.nan
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archivo',type=Path);ap.add_argument('--cache',type=Path);ap.add_argument('--tensores',type=Path,default=Path('../../R09/R09_1_tensores'));ap.add_argument('--out',type=Path,default=ROOT/'resultados');ap.add_argument('--smoke',action='store_true');a=ap.parse_args();smoke()
    if a.smoke:return
    assert (a.archivo is None)!=(a.cache is None)
    if a.archivo:
        check(ROOT.parent/'R15_1/prueba_ubuntu_r14.py','49ca099ce5dcd5eb73d57fec26cea259ba1b0959fcbb8f0ba07b182158608d03')
        from prueba_ubuntu_r14 import load_historical
        t,b=load_historical(a.archivo)
    else:
        t=np.load(check(a.cache/'t.npy','9dd882f161d57119ec5c7db84a53c0fe9e4dbafa32f5de220980a5f65d1460dd'),mmap_mode='r')[:3367239]
        b=np.load(check(a.cache/'b.npy','1d30a917e3864821963cbbefc346f3666fbc34eb0323abdc1134ed29a9b480dd'),mmap_mode='r')[:3367239]
    assert len(t)==3367239 and t[-1]<pd.Timestamp('2025-01-01',tz='UTC').value
    md=pd.read_csv(check(a.tensores/'muestras.csv','c7e4b6c5b273b3e281c5ebfd07406c6c15764b14d418f7c36d5591e69aca70a1'),usecols=['row_id','year','phase','start','end','duration','R','ATR_anchor'],nrows=11237,float_precision='round_trip')
    assert len(md)==11237 and md.year.max()==2024
    rows=[]
    for r in md.itertuples():
        i,j=np.searchsorted(t,[r.start,r.end]);q=b[i:j];assert len(q)==r.duration and np.array_equal(t[i:j],r.start+np.arange(r.duration)*M)
        assert np.isfinite(r.ATR_anchor) and r.ATR_anchor>0
        for h in H:
            if h>=r.duration:continue
            v=obs(q,h,r.ATR_anchor);assert abs(v[5]+v[6]-r.R)<1e-9
            if r.row_id%101==0:
                x,y=context(q,h,r.ATR_anchor);xx,yy=context(q[:max(h,1)],h,r.ATR_anchor)
                np.testing.assert_array_equal(x,xx);np.testing.assert_array_equal(y,yy)
            rows.append([r.row_id,r.year,r.phase,r.start,h,*v])
    z=pd.DataFrame(rows,columns=['row_id','year','phase','start','horizon','U0','D0','delta','FU','FD','U','D','EU','ED','AF','AE','AT',*SIG])
    z['known_R']=z.U0+z.D0;z['R']=z.U+z.D;z['period']=np.where(z.year<2020,'2016-19','2020-24')
    # R14.1 published mean future excursions and known range (same sample).
    expected={5:(15.725802449992246,15.81139711583191,5.422701193983563),15:(15.206729725538843,15.429399906962319,8.764878275701658),30:(14.56111024965111,14.642843851759963,12.13462552333695)}
    for h in (5,15,30):
        v=z[(z.horizon==h)&(z.year>=2020)]
        np.testing.assert_allclose(v[['FU','FD','known_R']].mean(),expected[h],rtol=0,atol=1e-10)
    print('Paridad R14.1 (5/15/30 min), rangos M1, prefijo y continuidad PASS',flush=True)
    summary=[];phase=[];corr=[];annual=[];tests=[];bins=[]
    for (h,period),g in z.groupby(['horizon','period']):
        meta=dict(horizon=h,period=period);summary.append(meta|stats(g))
        for k,v in g.groupby('phase'):phase.append(meta|dict(phase=k)|stats(v))
        if not h:continue
        for x in SIG:
            for target in ('AF','AE','AT'):
                corr.append(meta|dict(signal=x,target=target,rho=correlation(g,x,target)))
                for yr,v in g.groupby('year'):annual.append(meta|dict(signal=x,target=target,year=yr,rho=correlation(v,x,target)))
        if period!='2020-24':continue
        g=g.copy()
        for x in SIG:
            v=g[g.AF.notna()&(~np.isclose(g.AF,0,atol=1e-12))].copy()
            v['score']=np.where(np.isclose(v[x],0,atol=1e-12),.5,(np.sign(v[x])==np.sign(v.AF)).astype(float))
            ci=boot(v);acc=v.score.mean();yr=v.groupby('year').score.mean();direction=np.sign(acc-.5)
            stable=int(((yr-.5)*direction>0).sum())
            tests.append(dict(horizon=h,signal=x,n=len(v),persistence=acc,lo95=ci[0],hi95=ci[1],lo_sim=ci[2],hi_sim=ci[3],signed_effect=acc-.5,stable_years=stable,PASS=bool((ci[2]>.5 or ci[3]<.5) and abs(acc-.5)>=.02 and stable>=4)))
        g['pos_sign']=np.where(np.isclose(g.posicion,0,atol=1e-12),0,np.sign(g.posicion));g['pos_bin']=pd.cut(g.posicion.abs().clip(0,1),[-1e-12,1/3,2/3,1],labels=['bajo','medio','alto'])
        for (sg,bn),v in g.groupby(['pos_sign','pos_bin'],observed=True):
            bins.append(dict(horizon=h,sign=sg,bin=bn,n=len(v),FU=v.FU.mean(),FD=v.FD.mean(),EU=v.EU.mean(),ED=v.ED.mean(),mean_AF=v.AF.mean(),mean_AT=v.AT.mean(),p_F_up=(v.AF.dropna()>0).mean(),p_T_up=(v.AT.dropna()>0).mean()))
    a.out.mkdir(parents=True,exist_ok=True)
    for name,data in [('resumen',summary),('fases',phase),('correlaciones',corr),('anual',annual),('contrastes',tests),('posicion',bins)]:
        d=pd.DataFrame(data);d.to_csv(a.out/(name+'.csv'),index=False)
        if name=='resumen':print(d[d.period=='2020-24'][['horizon','n','FU','FD','EU','ED','known_share','AF_median_abs','AE_median_abs','AT_median_abs','AF_up','AT_up']].round(6).to_string(index=False))
        if name=='contrastes':print(d.round(6).to_string(index=False));print('Contrastes descriptivos materialidad y estabilidad:',d.PASS.sum(),'/',len(d))
    print('FIN R16.1. Sin entrenamiento, sin 2025–26.',flush=True)
if __name__=='__main__':main()
