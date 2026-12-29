#!/usr/bin/env python3
"""R18.2: causal residual ECDF mixture. Only frozen 2006–24 OOF, no model fits."""
import argparse, hashlib, json
from collections import deque
from pathlib import Path
import numpy as np
import r18_1 as old
from R18_0_verificar_C122 import score, pin, Q

PRE="f4d13bf5a935e3f2cbe87b78dbb119e144e6377489ee003b593c83488143c6b8"
OOF="e5acbbef31f808195917ece03fc96f22ef1087df5a9ea7e92cd2cca1035ec4c2"
REPORT="473b247c4fb709affd9071fbd4fd06cd8be4e4975dd805328764a644137b1984"
PHASES=old.PHASES
WEIGHTS=(.5,.8,1.)
NAMES=("MIX50","MIX80","Q_FASE252")
AUTH="R18.2_CALIBRATION_AUTHORIZED"
req=old.require

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def verified(p,h):
    req(sha(p)==h,"SHA distinto: "+str(p))
    return old.read_npz(p)

def empirical(groups, mass):
    # Per-quantile left inverse of weighted empirical CDF, including ties.
    a=np.concatenate(groups);w=np.concatenate([np.full(len(g),m/len(g)) for g,m in zip(groups,mass)])
    req(np.isfinite(a).all() and np.isclose(w.sum(),1),"Distribución inválida")
    order=np.argsort(a,axis=0,kind="stable");v=np.take_along_axis(a,order,axis=0)
    c=np.cumsum(w[order],axis=0);c[-1]=1.
    return v[np.argmax(c>=Q[None,:]-1e-12,axis=0),np.arange(5)]

def correct(d,base):
    n=len(base);y=d["R"];a=d["atr"];cut=d["cut"];end=d["end"];phase=d["phase"]
    req((np.diff(cut)>0).all() and (end>cut).all(),"Cronología inválida")
    emit=np.isfinite(base).all(1);valid=emit&np.isfinite(y)
    req(np.isfinite(a[emit]).all() and (a[emit]>0).all(),"ATR inválido")
    idx=np.flatnonzero(valid);idx=idx[np.argsort(end[idx],kind="stable")]
    gl=deque(maxlen=500);loc={p:deque(maxlen=252) for p in PHASES}
    p={k:base.copy() for k in NAMES};cross={k:np.zeros(n,bool) for k in NAMES}
    mode=np.full(n,"NO_EMISSION",dtype="U20");num=np.zeros((n,6),int);latest=np.full(n,-1,np.int64)
    j=0
    for i in range(n):
        while j<len(idx) and end[idx[j]]<=cut[i]:
            k=idx[j];req(k<i,"Residual futuro/current")
            z=(y[k]-base[k])/a[k];gl.append(z);loc[phase[k]].append(z);j+=1;last=end[k]
        if not emit[i]:continue
        num[i]=[len(gl)]+[len(loc[k]) for k in PHASES]
        latest[i]=last if j else -1
        if min(num[i,1:])>=100:
            mode[i]="LOCAL_MIX";groups=[np.asarray(loc[k]) for k in PHASES]; own=PHASES.index(phase[i])
            offsets=[empirical(groups,[(1-w)/5+(w if h==own else 0) for h in range(5)]) for w in WEIGHTS[:2]]
            offsets.append(empirical([groups[own]],[1.]))
        elif len(gl)==500:
            mode[i]="GLOBAL500";offsets=[empirical([np.asarray(gl)],[1.])]*3
        else:
            mode[i]="RAW_WARMUP";continue
        for name,z in zip(NAMES,offsets):
            raw=base[i]+a[i]*z
            cross[name][i]=(np.diff(raw)<0).any()
            p[name][i]=np.sort(np.maximum(raw,0))
    req((latest[emit]<=cut[emit]).all(),"Fuga de residuo")
    return p,mode,num,latest,cross

def is80(y,p):
    return p[:,4]-p[:,0]+10*(np.maximum(p[:,0]-y,0)+np.maximum(y-p[:,4],0))

def choose(d,variants,year):
    mask=(d["year"]>=year-3)&(d["year"]<year)&d["ready"]&d["observed"]
    # Additional annual embargo as frozen in R18.1; no unresolved label.
    import pandas as pd
    lim=(pd.Timestamp(f"{year}-01-01",tz="UTC")-pd.offsets.BDay(1)).value
    mask&=d["end"]<lim
    req(mask.sum()>0 and all((mask&(d["year"]==j)).any() for j in range(year-3,year)),"Falta validación interna")
    losses={k:float(is80(d["R"][mask],variants[k][mask]).mean()) for k in NAMES[:2]}
    name=min(NAMES[:2],key=lambda k:losses[k]) # tie goes to .5
    req(all(np.isfinite(v) for v in losses.values()),"Pérdida interna inválida")
    return name,{"n":int(mask.sum()),"years":list(range(year-3,year)),"IS80":losses,"selected":name}

def load_inputs(pre,run):
    d=verified(pre/"R18_1_PRE.npz",PRE);old.check_time(d)
    f=verified(run/"predicciones_OOF.npz",OOF)
    req(sha(run/"informe_R18_1.json")==REPORT,"Informe R18.1 distinto")
    r=json.loads((run/"informe_R18_1.json").read_text())
    req(r["holdout_accessed"] is False and r["prepared_sha256"]==PRE and r["predictions_sha256"]==OOF,"Procedencia")
    for k in ("start","end","cut","year","phase","duration","ready","ready2","observed","R","archive"):
        req(np.array_equal(f[k],d[k],equal_nan=True) if f[k].dtype.kind=="f" else np.array_equal(f[k],d[k]),"Clave distinta "+k)
    req(set(np.unique(d["year"]))==set(range(2006,2025)) and len(d["year"])==24785,"Universo")
    arch=np.isin(np.arange(len(d["year"])),d["archive"])
    req(arch.sum()==6449 and (d["year"][arch]>=2020).all(),"Archivo")
    valid=d["ready"]&(d["year"]>=2016)
    req(np.isfinite(f["B0"][valid]).all() and np.isnan(f["B0"][~valid]).all(),"Emisiones B0")
    for k in ("B0","B1","M","C11","PLACEBO","B0_PRE2","CALENDAR","ATR_MOVIL","R17"):
        z=score(d["R"][arch],f[k][arch])
        for a in ("pinball","mae_P50","rmse_P50"):
            req(abs(z[a]-r["metrics"][k][a])<=1e-9,"Paridad "+k+" "+a)
        for a in ("coverage","width","IS"):
            req(abs(z["interval80"][a]-r["metrics"][k]["interval80"][a])<=1e-9,"Paridad intervalo "+k)
    return d,f,arch

def prefix(d,base,p,mode,num,latest,cross):
    # Independently run truncated prefixes; hide labels not resolved at each chosen cut.
    checks=[]
    for j in d["prefix_ids"]:
        j=int(j);size=j+1
        x={k:d[k][:size].copy() for k in ("R","atr","cut","end","phase")}
        x["R"][x["end"]>x["cut"][-1]]=np.nan
        pp,mm,nn,ll,cc=correct(x,base[:size])
        for k in NAMES:
            req(np.array_equal(pp[k][-1],p[k][j],equal_nan=True) and cc[k][-1]==cross[k][j],"Prefijo "+k)
        req(mm[-1]==mode[j] and np.array_equal(nn[-1],num[j]) and ll[-1]==latest[j],"Historial prefijo")
        checks.append(int(d["year"][j]))
    return checks

def alerts(d,f,p,choices,arch):
    from sklearn.metrics import average_precision_score
    out={}
    ref=d["X"][:,list(d["names"]).index("ref_q80")]
    for yr in range(2020,2025):
        out[str(yr)]={}
        for ph in PHASES:
            prev=(d["year"]>=yr-3)&(d["year"]<yr)&d["ready"]&(d["phase"]==ph)
            cur=arch&(d["year"]==yr)&(d["phase"]==ph)
            event=d["R"][cur]>=40;rel=d["R"][cur]>=ref[cur]
            name=choices[str(yr)]["selected"];tab={}
            for k,q in (("B0",f["B0"]),("Q_FASE252",p["Q_FASE252"]),("MIX",p[name])):
                h=q[prev,4];h=h[np.isfinite(h)];req(len(h)>=40,"Historial aviso")
                th=float(np.quantile(h,.9));a=q[cur,4]>=th
                ok=event.sum()>=30 and (~event).sum()>=30
                precision=float(event[a].mean()) if ok and a.any() else None
                tab[k]={"threshold":th,"n":int(cur.sum()),"events":int(event.sum()),"alerts":int(a.sum()),"hits":int((a&event).sum()),"notice_rate":float(a.mean()),"precision":precision,
                        "recall":float(a[event].mean()) if ok else None,"average_precision":float(average_precision_score(event,q[cur,4])) if ok else None,
                        "base_rate":float(event.mean()),"gain":precision/float(event.mean()) if precision is not None else None,
                        "relative_P80_events":int(rel.sum()),"relative_P80_hits":int((a&rel).sum())}
            tab["comparable_rate"]=abs(tab["MIX"]["notice_rate"]-tab["Q_FASE252"]["notice_rate"])<=.02
            out[str(yr)][ph]=tab
    return out

def evaluate(d,f,arch,out):
    # Complete internal calibration and power before generating external corrections.
    n0=int((d["year"]<2020).sum())
    inner={k:d[k][:n0] for k in ("start","R","atr","cut","end","phase","year","ready","observed")}
    ip,*_=correct(inner,f["B0"][:n0])
    internal=(inner["year"]>=2017)&inner["ready"]&inner["observed"]
    chosen0,rec0=choose(inner,ip,2020)
    power=old.power(inner,is80(inner["R"],ip[chosen0]),is80(inner["R"],ip["Q_FASE252"]),internal)
    power["scope"]="Approximate, conditional on selection using same internal years; may be optimistic; no independent confirmation"
    old.dump(out/"potencia_PRE_EXTERNA.json",power)
    print("POTENCIA:",json.dumps(power),flush=True)
    p,mode,num,latest,cross=correct(d,f["B0"])
    for k in NAMES:req(np.array_equal(ip[k],p[k][:n0],equal_nan=True),"Prefijo interno")
    checks=prefix(d,f["B0"],p,mode,num,latest,cross)
    selected=f["B0"].copy();selected_weight=np.full(len(selected),np.nan);choices={}
    for yr in range(2020,2025):
        name,r=choose(d,p,yr);m=(d["year"]==yr)&d["ready"]
        selected[m]=p[name][m];selected_weight[m]=.5 if name=="MIX50" else .8
        choices[str(yr)]=r;print("Corte",yr,r,flush=True)
    y=d["R"];models={k:f[k] for k in ("B0","C11","CALENDAR","ATR_MOVIL","R17","B0_PRE2")}
    models.update(Q_FASE252=p["Q_FASE252"],MIX=selected)
    metrics={k:score(y[arch],v[arch]) for k,v in models.items()}
    loss={k:is80(y,v) for k,v in models.items()};m=loss["MIX"];b=loss["Q_FASE252"]
    ci={str(w):old.bootstrap(d,arch,m,b,w) for w in (4,2,8)}
    annual={str(v):old.reduction(m[arch&(d["year"]==v)],b[arch&(d["year"]==v)]) for v in range(2020,2025)}
    phase={ph:old.reduction(m[arch&(d["phase"]==ph)],b[arch&(d["phase"]==ph)]) for ph in PHASES}
    loo={str(v):old.reduction(m[arch&(d["year"]!=v)],b[arch&(d["year"]!=v)]) for v in range(2020,2025)}
    details={}
    for field in ("year","phase","duration"):
        details[field]={str(v):{k:score(y[ix],q[ix]) for k,q in models.items()} for v in np.unique(d[field][arch]) for ix in [arch&(d[field]==v)]}
    details["year_phase"]={str(v):{ph:{k:score(y[ix],q[ix]) for k,q in models.items()} for ph in PHASES for ix in [arch&(d["year"]==v)&(d["phase"]==ph)]} for v in range(2020,2025)}
    s=metrics["MIX"];r=metrics["Q_FASE252"]
    common=arch&(mode=="LOCAL_MIX");additional=(d["year"]>=2020)&d["ready"]&d["observed"]&~arch
    extras={}
    for n,ix in (("common",common),("additional",additional)):
        extras[n]={k:score(y[ix],q[ix]) for k,q in models.items() if np.isfinite(q[ix]).all()} if ix.any() else {}
    # C122 raw is frozen; do not promote based on any secondary comparison.
    gates={"IS80_reduction_ge_1pct":ci["4"]["point"]>=.01,"adjusted_LI_positive":ci["4"]["CI98_333"][0]>0,
           "pinball_no_worse_B0":s["pinball"]<=metrics["B0"]["pinball"],
           "coverage_global_78_82":.78<=s["interval80"]["coverage"]<=.82,
           "phase_deviation_le_5pp":all(abs(v["MIX"]["interval80"]["coverage"]-.8)<=.05+1e-12 for v in details["phase"].values()),
           "width_no_increase_vs_control":s["interval80"]["width"]<=r["interval80"]["width"],
           "4_of_5_years":sum(v>0 for v in annual.values())>=4,"3_of_5_phases":sum(v>0 for v in phase.values())>=3,
           "no_phase_worse_3pct":all(v>=-.03 for v in phase.values()),"block_sign":all(ci[str(w)]["bootstrap_median"]>0 for w in (2,8)),
           "leave_year_sign":all(v>0 for v in loo.values())}
    status="EXPLORATORY_PASS" if all(gates.values()) else "NO_PROMOTE"
    if ci["4"]["CI98_333"][1]<.01:status="CLOSE_BELOW_PRACTICAL"
    elif not power["adequate_at_1pct"]:status="EXPLORATORY_UNDERPOWERED" if all(gates.values()) else "NO_PROMOTE_UNDERPOWERED"
    # Predictions, availability and losses stay local.
    pr=out/"predicciones_R18_2.npz";ls=out/"perdidas_R18_2.npz"
    np.savez_compressed(pr,start=d["start"],end=d["end"],cut=d["cut"],year=d["year"],phase=d["phase"],archive=d["archive"],R=y,mode=mode,history_counts=num,last_resolved=latest,weight=selected_weight,**models)
    np.savez_compressed(ls,archive=arch,**{"IS80_"+k:v for k,v in loss.items()},**{"PB_"+k:pin(y,v) for k,v in models.items()})
    result={"stage":"R18.2","status":status,"primary":ci,"gates":gates,"metrics":metrics,"details":details,"year":annual,"phase":phase,"leave_year_out":loo,
            "power":power,"choices":choices,"alerts":alerts(d,f,p,choices,arch),"contrasts_IS80":{k:old.bootstrap(d,arch,m,v,4) for k,v in loss.items() if k!="MIX"},
            "extra":extras,"common_CI":old.bootstrap(d,common,m,b,4) if common.any() else None,
            "counts":{"archive":int(arch.sum()),"common":int(common.sum()),"additional":int(additional.sum()),"modes":{k:int((arch&(mode==k)).sum()) for k in np.unique(mode)}},
            "crossings_before_sort":{"control":int(cross["Q_FASE252"][arch].sum()),"selected":int(((cross["MIX50"]&(selected_weight==.5))|(cross["MIX80"]&(selected_weight==.8)))[arch].sum())},
            "point_improvement_vs_B0":s["mae_P50"]<=.99*metrics["B0"]["mae_P50"] and s["rmse_P50"]<=metrics["B0"]["rmse_P50"],"interval80_narrower_vs_control":s["interval80"]["width"]<=.98*r["interval80"]["width"] and .78<=s["interval80"]["coverage"]<=.82 and abs(s["interval80"]["coverage"]-.8)<=abs(r["interval80"]["coverage"]-.8)+.005,"prefix_years":checks,"PRE2_equal_B0_archive":bool(np.array_equal(f["B0"][arch],f["B0_PRE2"][arch])),"B0_unchanged_sha256":OOF,"prepared_sha256":PRE,"report_R18_1_sha256":REPORT,"script_sha256":sha(Path(__file__)),
            "predictions_sha256":sha(pr),"loss_sha256":sha(ls),"holdout_accessed":False,"model_refits":0,"clock":"PROVISIONAL","historical_development_only":True}
    old.dump(out/"informe_R18_2.json",result)
    print(json.dumps({k:result[k] for k in ("stage","status","primary","gates","choices","counts")},indent=2))
    print("Informe:",out/"informe_R18_2.json")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--verify",action="store_true");g.add_argument("--execute",action="store_true")
    ap.add_argument("--prepared",type=Path,required=True);ap.add_argument("--r18-1",type=Path,required=True)
    ap.add_argument("--out",type=Path);ap.add_argument("--authorization")
    a=ap.parse_args()
    if a.execute:req(a.authorization==AUTH and a.out is not None and not a.out.exists(),"Falta autorización explícita o salida no nueva")
    else:req(a.authorization is None and a.out is None,"Verificación sin experimentos")
    d,f,arch=load_inputs(a.prepared,a.r18_1)
    print("INPUTS_VERIFIED",int(arch.sum()),"B0 intacto",flush=True)
    if a.execute:
        req(not any(a.out.resolve().is_relative_to(p.resolve()) for p in (a.prepared,a.r18_1)),"Salida dentro de las entradas")
        a.out.mkdir(parents=True);evaluate(d,f,arch,a.out)
if __name__=="__main__":main()
