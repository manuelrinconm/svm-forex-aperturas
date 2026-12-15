"""P06.0 synthetic-only controls. No historical loader or training."""
from datetime import datetime, timedelta
from fractions import Fraction
from caracterizacion.contrato_p06 import anchor, iso, seal, MIN, METHODS, FEATURES
import math

def utc(s):
    t=datetime.fromisoformat(s.replace("Z","+00:00"))
    if iso(t)!=s:
        raise ValueError("Noncanonical UTC")
    return t

def event(plaza,t):
    iso(t)
    if not 2016<=t.year<=2019:
        raise ValueError("Outside internal design")
    # All three opening UTC dates agree with their local calendar date.
    if anchor(t.date(),plaza)[0]!=t:
        raise ValueError("Invalid agenda")
    return {"plaza":plaza,"t":iso(t),"start":iso(t-61*MIN),
            "cut":iso(t-MIN),"end":iso(t+30*MIN),"day":t.date().isoformat()}

def key(r):
    return r["plaza"],r["t"]

def check_events(rows):
    seen=set()
    for r in rows:
        if r!=event(r["plaza"],utc(r["t"])):
            raise ValueError("Event interval inconsistent")
        k=key(r)
        if k in seen:
            raise ValueError("Duplicate event")
        seen.add(k)
    return seen

def purged_fit(train,validation,available):
    """available maps training keys to label availability UTC or None.
    Conservatively purge entire UTC date if any training envelope crosses
    the earliest validation input. No labels used from unobserved events.
    """
    train=list(train); validation=list(validation)
    if not train or not validation:
        raise ValueError("Empty split")
    a=check_events(train); b=check_events(validation)
    if a&b:
        raise ValueError("Shared event")
    if set(available)!=a:
        raise ValueError("Availability ledger mismatch")
    first=min(utc(r["start"]) for r in validation)
    first_cut=min(utc(r["cut"]) for r in validation)
    first_day=min(r["day"] for r in validation)
    if any(r["day"]>=first_day for r in train):
        raise ValueError("Nonchronological or split UTC day")
    purge=set()
    missing=[]
    for r in train:
        k=key(r); receipt=available[k]
        if utc(r["end"])>first:
            purge.add(r["day"])
        if receipt is None:
            missing.append(k)
        else:
            t=utc(receipt)
            if t<utc(r["end"]):
                raise ValueError("Label before close")
            if t>first_cut:
                purge.add(r["day"])
    keep=[key(r) for r in train if r["day"] not in purge and key(r) not in missing]
    return {"keep":keep,"purged_dates":sorted(purge),"missing":missing}

def join_common(emissions,outcome,asof):
    """Synthetic four-method ledger, one common event, separate supports."""
    if set(emissions)!=set(METHODS):
        raise ValueError("Incomplete methods; contrast invalid")
    rows=[emissions[m] for m in METHODS]
    r0=rows[0]
    for m,r in zip(METHODS,rows):
        if r["method"]!=m or r["seal"]!=seal({k:v for k,v in r.items() if k!="seal"}):
            raise ValueError("Invalid emission seal")
        if any(r[k]!=r0[k] for k in ("plaza","t","corte","inputs","version","cut_fit")):
            raise ValueError("Non-comparable event")
    e=event(r0["plaza"],utc(r0["t"]))
    if utc(asof)<utc(e["end"]):
        raise ValueError("Immature outcome")
    if outcome is not None and outcome not in ((0,0),(0,1),(1,1)):
        raise ValueError("Invalid label")
    return {"key":key(e),"day":e["day"],"y":outcome,
            "p":{m:r["p_inf"] for m,r in zip(METHODS,rows)},
            "p_sup":{m:r["p_sup"] for m,r in zip(METHODS,rows)},
            "s":{m:r["state"]=="selected" for m,r in zip(METHODS,rows)},
            "eligible":all(emissions[m]["state"]!="warmup" for m in ("P2","P3")),
            "seals":{m:r["seal"] for m,r in zip(METHODS,rows)}}

def mean(v):
    return sum(v)/len(v) if v else None

def diff(a,b):
    return None if a is None or b is None else a-b

def summarize(rows):
    rows=list(rows)
    if len({tuple(r["key"]) for r in rows})!=len(rows):
        raise ValueError("Duplicate evaluation")
    if len({(r["key"][0],r["day"][:4]) for r in rows})>1:
        raise ValueError("Summarize one plaza-year at a time")
    eligible=[r for r in rows if r["eligible"]]
    s=[r for r in eligible if r["y"] is not None]
    p=[r for r in rows if r["y"] is not None]
    prevalence=mean([r["y"][0] for r in s])
    ppv={m:mean([r["y"][0] for r in s if r["s"][m]]) for m in ("P2","P3")}
    bs={m:mean([(r["p"][m]-r["y"][0])**2 for r in p]) for m in METHODS}
    cov={m:mean([int(r["s"][m]) for r in eligible]) for m in ("P2","P3")}
    comparable=all(v is not None and .15-1e-12<=v<=.25+1e-12 for v in cov.values()) and abs(cov["P2"]-cov["P3"])<=.02+1e-12
    g=[diff(ppv["P3"],ppv["P2"]),diff(ppv["P3"],prevalence),diff(bs["P2"],bs["P3"]),diff(bs["P0"],bs["P3"])]
    return dict(n_probability=len(p),n_selection=len(s),n_eligible=len(eligible),
                prevalence=prevalence,prevalence_all=mean([r["y"][0] for r in p]),
                ppv=ppv,brier=bs,coverage=cov,comparable=comparable,G=g,
                theta=[None if x is None else x-(.05 if i<2 else 0) for i,x in enumerate(g)])

def identification(rows,reference="P2",include_missing=False):
    """Exact sharp bounds, shared event labels; no independent worst cases."""
    if reference not in ("P2","all"):
        raise ValueError("Invalid reference")
    r=[a for a in rows if a["eligible"] and (include_missing or a["y"] is not None)]
    if len({tuple(a["key"]) for a in r})!=len(r):
        raise ValueError("Duplicate")
    n3=sum(a["s"]["P3"] for a in r)
    nref=len(r) if reference=="all" else sum(a["s"]["P2"] for a in r)
    if not n3 or not nref:
        return None
    low=high=Fraction(0)
    for a in r:
        w=Fraction(int(a["s"]["P3"]),n3)-Fraction(int(reference=="all" or a["s"]["P2"]),nref)
        lo,hi=a["y"] if a["y"] is not None else (0,1)
        low+=min(w*lo,w*hi)
        high+=max(w*lo,w*hi)
    return low,high
