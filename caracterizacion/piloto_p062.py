"""P06.2 authorized internal probabilistic pilot. No external years, power or trades."""
import argparse,csv,json,math,hashlib
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from collections import Counter
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from caracterizacion.contrato_p06 import FEATURES,METHODS,CLOCK,Selector,seal,label,iso
from caracterizacion.controles_p06 import event,key,utc,purged_fit,join_common,summarize,identification

HASHES={"agenda.csv":"3fd5541c8c6bf4eaa2180476dbcd798dda0619984c09d908f1eb179bb91a4058",
"entrada.csv":"44c5da451c97dfd18834de10cb18cfce0822006c2d0117046fc3d232a1e2ddf3",
"resultado.csv":"d9c2f9151edf737e5202ded79b828293379fcd38710fa101ab56334292811506"}
YEARS=(2018,2019)
LAM=.01

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def read(p):
    d={}
    with p.open(newline="",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k=(r["plaza"],r["apertura_utc"])
            if k in d or not 2016<=int(k[1][:4])<=2019:
                raise ValueError("Duplicate or prohibited year")
            d[k]=r
    return d

def load(p):
    for n,h in HASHES.items():
        if digest(p/n)!=h:
            raise ValueError("Frozen input mismatch "+n)
    a,x,y=(read(p/n) for n in HASHES)
    if len(a)!=3129 or set(a)!=set(x) or set(a)!=set(y):
        raise ValueError("Key mismatch")
    events={}; inputs={}; labels={}
    for k,r in a.items():
        e=event(k[0],utc(k[1]))
        if any(r[q]!=e[z] for q,z in (("fecha_utc","day"),("inicio_pre60","start"),("corte_utc","cut"),("fin_objetivo","end"))):
            raise ValueError("Calendar mismatch")
        events[k]=e
        v=x[k]; w=y[k]
        if any(q["fecha_local"]!=r["fecha_local"] for q in (v,w)) or v["corte_utc"]!=e["cut"] or w["madurez_utc"]!=e["end"]:
            raise ValueError("Clock mismatch")
        cov=[int(v["pre60_"+q]) for q in ("validos","invalidos","ausentes")]
        if sum(cov)!=60 or min(cov)<0 or int(v["emision_teorica"])!=int(cov[0]==60):
            raise ValueError("Mask mismatch")
        if cov[0]==60:
            f={q:float(v[q]) for q in FEATURES}
            if not all(math.isfinite(z) for z in f.values()) or f["A30"]<0 or not 0<=f["E30"]<=1 or not 0<=f["X30"]<=1:
                raise ValueError("Feature domain")
            inputs[k]=f
        else:
            if any(v[q] for q in FEATURES):
                raise ValueError("Missing inputs nonempty")
        if w["observable"]=="1":
            z=label(k[0],int(w["d_ticks"]),int(w["m_inf_ticks"]) if w["m_inf_ticks"] else None,int(w["m_sup_ticks"]) if w["m_sup_ticks"] else None)
            if z!=(int(w["Y_inf"]),int(w["Y_sup"])):
                raise ValueError("Label mismatch")
            labels[k]=z
        elif w["Y_inf"] or w["Y_sup"]:
            raise ValueError("Unobservable label")
    if len(set(inputs)&set(labels))!=3114:
        raise ValueError("Support changed")
    return events,inputs,labels

def design(x,method,knots):
    z=np.log1p(x[:,0])
    cols=[z,np.maximum(z-knots[0],0),np.maximum(z-knots[1],0),x[:,1]]
    if method=="P3": cols.extend([x[:,2],x[:,3]])
    return np.column_stack(cols)

def objective(beta,A,y):
    eta=A@beta
    loss=np.mean(np.logaddexp(0,eta)-y*eta)+LAM*np.dot(beta[1:],beta[1:])
    grad=A.T@(expit(eta)-y)/len(y)
    grad[1:]+=2*LAM*beta[1:]
    return loss,grad

def fit(x,y,method):
    prior=float((y.sum()+.5)/(len(y)+1))
    if method=="P0": return dict(method=method,prior=prior)
    if method=="P1":
        cuts=np.quantile(x[:,0],[1/3,2/3])
        group=np.searchsorted(cuts,x[:,0],side="left")
        counts=[int(sum(group==i)) for i in range(3)]
        rates=[float((sum(y[group==i])+.5)/(counts[i]+1)) if counts[i]>=30 else prior for i in range(3)]
        return dict(method=method,cuts=cuts.tolist(),counts=counts,rates=rates,prior=prior)
    if len(set(y))!=2: raise RuntimeError("Missing class")
    knots=np.quantile(np.log1p(x[:,0]),[1/3,2/3])
    D=design(x,method,knots)
    med=np.median(D,axis=0)
    scale=np.quantile(D,.75,axis=0)-np.quantile(D,.25,axis=0)
    keep=scale>0
    A=np.column_stack([np.ones(len(x)),(D[:,keep]-med[keep])/scale[keep]])
    start=np.zeros(A.shape[1]);start[0]=math.log(prior/(1-prior))
    opt=minimize(objective,start,args=(A,y),jac=True,method="L-BFGS-B",
        options=dict(ftol=1e-15,gtol=1e-9,maxiter=5000,maxls=50))
    loss,grad=objective(opt.x,A,y)
    gn=float(np.max(np.abs(grad)))
    if not opt.success or not np.isfinite(opt.x).all() or gn>1e-7:
        raise RuntimeError(f"Optimizer {opt.message}, gradient={gn}")
    return dict(method=method,knots=knots.tolist(),med=med.tolist(),scale=scale.tolist(),
        keep=keep.tolist(),beta=opt.x.tolist(),loss=float(loss),grad_max=gn,iterations=int(opt.nit))

def predict(m,x):
    if m["method"]=="P0": return np.full(len(x),m["prior"])
    if m["method"]=="P1": return np.asarray(m["rates"])[np.searchsorted(m["cuts"],x[:,0],side="left")]
    D=design(x,m["method"],m["knots"]); keep=np.asarray(m["keep"])
    A=np.column_stack([np.ones(len(x)),(D[:,keep]-np.asarray(m["med"])[keep])/np.asarray(m["scale"])[keep]])
    return expit(A@np.asarray(m["beta"]))

def matrix(keys,x): return np.array([[x[k][q] for q in FEATURES] for k in keys],dtype=float)

def support(events,x,y):
    rows=[]
    for yr in range(2016,2020):
        for p in CLOCK:
            ks=[k for k,e in events.items() if k[0]==p and e["day"].startswith(str(yr))]
            pairs=[k for k in ks if k in x and k in y]
            rec=dict(year=yr,plaza=p,agenda=len(ks),pairs=len(pairs))
            if len(pairs)<200 or len(pairs)/len(ks)<.9: raise ValueError("Annual support")
            if p=="Tokio":
                for summer in (False,True):
                    sub=[k for k in ks if utc(k[1]).weekday()==0 and bool(utc(k[1]).astimezone(ZoneInfo("America/New_York")).dst())==summer]
                    n=sum(k in x and k in y for k in sub)
                    if not sub or n/len(sub)<.8: raise ValueError("Tokyo Monday support")
                    rec["lunes_verano" if summer else "lunes_invierno"]=[n,len(sub)]
            rows.append(rec)
    return rows

def pilot(events,x,y):
    checks=support(events,x,y)
    sel=Selector(); fits=[]; emissions=[]; evals=[]; failures=[]; folds=[]
    for year in YEARS:
        tr=[e for e in events.values() if int(e["day"][:4])<year]
        te=[e for e in events.values() if int(e["day"][:4])==year]
        cut=min(e["cut"] for e in te)
        pur=purged_fit(tr,te,{key(e):e["end"] if key(e) in y else None for e in tr})
        folds.append(dict(year=year,cut=cut,purged=pur["purged_dates"],missing=len(pur["missing"])))
        for p in CLOCK:
            train=[k for k in pur["keep"] if k[0]==p and k in x]
            test=sorted([key(e) for e in te if e["plaza"]==p and key(e) in x],key=lambda k:k[1])
            X=matrix(train,x); Z=matrix(test,x); Y=np.array([y[k] for k in train])
            models={}; preds={}
            for m in METHODS:
                for j,target in enumerate(("inf","sup")):
                    try:
                        f=fit(X,Y[:,j],m)
                        f.update(year=year,plaza=p,target=target,n=len(train),positives=int(Y[:,j].sum()),train_keys_hash=seal(train),fit_cut=cut)
                        f["hash"]=seal(f)
                        fits.append(f); models[m,j]=f; preds[m,j]=predict(f,Z)
                    except RuntimeError as exc:
                        failures.append(dict(year=year,plaza=p,method=m,target=target,error=str(exc)))
            if len(preds)!=8:
                for k in test: emissions.append(dict(plaza=p,t=k[1],year=year,state="invalid_fold",reason="fit_failed"))
                continue
            sealed=[]
            for i,k in enumerate(test):
                em={}
                for m in METHODS:
                    r=sel.emit(p,m,utc(k[1]),float(preds[m,0][i]),float(preds[m,1][i]),utc(cut),x[k])
                    r["fit_hashes"]=[models[m,j]["hash"] for j in (0,1)]
                    r["input_hash"]=seal(x[k])
                    r["seal"]=seal({a:b for a,b in r.items() if a!="seal"})
                    em[m]=r;emissions.append(r)
                sealed.append((k,em))
            # Only join observed outcomes after all emissions of plaza-year are sealed.
            for k,em in sealed:
                evals.append(join_common(em,y.get(k),events[k]["end"]))
    return fits,emissions,evals,failures,folds,checks

def report(evals,emissions):
    out=[]
    for yr in YEARS:
        for p in CLOCK:
            rows=[r for r in evals if r["key"][0]==p and r["day"].startswith(str(yr))]
            if not rows: continue
            s=summarize(rows); elig=[r for r in rows if r["eligible"]]; scored=[r for r in rows if r["y"] is not None]
            s.update(year=yr,plaza=p,selected={m:sum(r["s"][m] for r in elig) for m in METHODS},
                     selected_scored={m:sum(r["s"][m] and r["y"] is not None for r in elig) for m in METHODS},
                     hits={m:sum(r["s"][m] and r["y"] is not None and r["y"][0] for r in elig) for m in METHODS},
                     common_selected=sum(r["s"]["P2"] and r["s"]["P3"] for r in elig),
                     brier_sup={m:float(np.mean([(r["p_sup"][m]-r["y"][1])**2 for r in scored])) for m in METHODS},
                     crossings={m:sum(r.get("method")==m and r.get("plaza")==p and r["t"].startswith(str(yr)) and r["p_inf_raw"]>r["p_sup_raw"] for r in emissions) for m in METHODS})
            for ref in ("P2","all"):
                for missing in (False,True):
                    b=identification(rows,ref,missing);s[f"bounds_{ref}_{missing}"]=[float(v) for v in b] if b is not None else None
            out.append(s)
    return out

def run(source,out):
    if out.exists():raise FileExistsError(out)
    events,x,y=load(source)
    fits,em,ev,fail,folds,checks=pilot(events,x,y)
    annual=report(ev,em)
    out.mkdir(parents=True)
    for n,rows in (("ajustes.json",fits),("emisiones.json",em),("evaluaciones.json",ev)):
        (out/n).write_text(json.dumps(rows,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    result=dict(version="P06.2-v1",years_evaluated=list(YEARS),last_fit_year=2018,external=False,reserve=False,idealizado=True,
        n_models=len(fits),n_emissions=len(em),n_evaluations=len(ev),failures=fail,folds=folds,support=checks,annual=annual,
        hashes={n:digest(out/n) for n in ("ajustes.json","emisiones.json","evaluaciones.json")},
        estado="piloto interno; potencia y confirmacion pendientes")
    (out/"resumen.json").write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,allow_nan=False),flush=True)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();run(a.source,a.out)
