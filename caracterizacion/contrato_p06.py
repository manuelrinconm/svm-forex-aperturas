"""P06.0: primitives for synthetic contract tests only. No data loader or trainer."""
from collections import deque
from datetime import date, datetime, time, timedelta, timezone
from fractions import Fraction
from hashlib import sha256
import json
import math
from zoneinfo import ZoneInfo

UTC=timezone.utc
MIN=timedelta(minutes=1)
ANCHORS={"Tokio":(Fraction("11/2"),Fraction("23/5")),
         "Londres":(Fraction(10),Fraction("17/2")),
         "Nueva York":(Fraction("113/15"),Fraction("77/10"))}
CLOCK={"Tokio":("Asia/Tokyo",9),"Londres":("Europe/London",8),
       "Nueva York":("America/New_York",8)}
FEATURES=("A30","R","E30","X30")
METHODS=("P0","P1","P2","P3")


def iso(t):
    if t.tzinfo is None or t.utcoffset()!=timedelta(0) or t.microsecond:
        raise ValueError("Require UTC seconds")
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def anchor(day,plaza):
    if not 2016<=day.year<=2019 or day.weekday()>=5:
        raise ValueError("Synthetic pilot calendar only")
    zone,h=CLOCK[plaza]
    t=datetime.combine(day,time(h),ZoneInfo(zone)).astimezone(UTC)
    return t,t-MIN,t+30*MIN


def label(plaza,d_ticks,lo_ticks,hi_ticks,complete=True):
    """Exact comparisons in tenths of a pip; None means unknown, not negative."""
    if not complete:
        return None
    if type(d_ticks) is not int or d_ticks<0:
        raise ValueError("Invalid displacement")
    if d_ticks==0:
        if lo_ticks is not None or hi_ticks is not None:
            raise ValueError("V2 undefined drawdown for zero")
        return (0,0)
    if any(type(x) is not int for x in (lo_ticks,hi_ticks)) or not 0<=lo_ticks<=hi_ticks:
        raise ValueError("Invalid V2 bounds")
    a,b=ANCHORS[plaza]
    d,lo,hi=(Fraction(v,10) for v in (d_ticks,lo_ticks,hi_ticks))
    return (int(d>=a and hi<=b),int(d>=a and lo<=b))


def prewindow(t,bars,require_receipt=False):
    """Synthetic (UTC start, valid flag, receipt UTC or None) triples."""
    iso(t)
    bars=list(bars)
    c=t-MIN
    expected={c-i*MIN for i in range(1,61)}
    seen=set()
    for start,valid,receipt in bars:
        iso(start)
        if start in seen or start not in expected:
            raise ValueError("Duplicate or outside prewindow")
        seen.add(start)
        if type(valid) is not bool:
            raise ValueError("Invalid validity flag")
        if receipt is not None:
            iso(receipt)
            if receipt<start+MIN:
                raise ValueError("Receipt before candle closes")
    return len(seen)==60 and all(valid and
        (not require_receipt or receipt is not None and receipt<=c)
        for _,valid,receipt in bars)


def inputs(a30,a60,e30,pos):
    vals=(a30,a60,e30,pos)
    if not all(math.isfinite(x) for x in vals) or min(a30,a60)<0 or not 0<=e30<=1 or not 0<=pos<=1:
        raise ValueError("Invalid features")
    return dict(zip(FEATURES,(a30,math.log((a30+.1)/(a60+.1)),e30,abs(2*pos-1))))


def ordered(p,q):
    if not all(math.isfinite(x) and 0<=x<=1 for x in (p,q)):
        raise ValueError("Invalid probability")
    return p,max(p,q)


def digest_key(plaza,t):
    return sha256(f"P06-v1|{plaza}|{iso(t)}".encode()).hexdigest()


def seal(record):
    return sha256(json.dumps(record,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


class Selector:
    """Independent causal queues; no label argument. History survives annual refits."""
    def __init__(self):
        self.history={}
        self.last={}

    def emit(self,plaza,method,t,p,q,cut_fit,features):
        if plaza not in CLOCK or method not in METHODS or not 2016<=t.year<=2019:
            raise ValueError("Synthetic pilot scope")
        if set(features)!=set(FEATURES) or not all(math.isfinite(v) for v in features.values()):
            raise ValueError("Forbidden or missing input")
        iso(t)
        iso(cut_fit)
        local=t.astimezone(ZoneInfo(CLOCK[plaza][0])).date()
        if anchor(local,plaza)[0]!=t:
            raise ValueError("Not a scheduled opening")
        if cut_fit>t-MIN:
            raise ValueError("Immature fit")
        k=(plaza,method)
        if k in self.last and t<=self.last[k]:
            raise ValueError("Duplicate or out-of-order emission")
        p1,p2=ordered(p,q)
        tie=digest_key(plaza,t)
        h=self.history.setdefault(k,deque(maxlen=60))
        key=(p1,tie)
        state="warmup" if len(h)<60 else ("selected" if sum(x>key for x in h)<12 else "abstain")
        r=dict(plaza=plaza,method=method,t=iso(t),corte=iso(t-MIN),cut_fit=iso(cut_fit),
               version="P06-v1-propuesta",inputs=dict(features),p_inf_raw=p,p_sup_raw=q,
               p_inf=p1,p_sup=p2,prior=len(h),history_hash=seal(list(h)),tie=tie,state=state)
        r["seal"]=seal(r)
        h.append(key)
        self.last[k]=t
        return r


def evaluate(p2,p3,outcome,asof):
    """No alteration of sealed emissions. Labels are joined after maturity."""
    for r in (p2,p3):
        if seal({k:v for k,v in r.items() if k!="seal"})!=r["seal"]:
            raise ValueError("Emission altered")
    if (p2["method"],p3["method"])!=("P2","P3") or any(p2[k]!=p3[k] for k in ("plaza","t","corte","inputs")):
        raise ValueError("Non-comparable emissions")
    t=datetime.fromisoformat(p2["t"].replace("Z","+00:00"))
    iso(asof)
    if asof<t+30*MIN:
        raise ValueError("Label immature")
    if outcome is not None and outcome not in ((0,0),(0,1),(1,1)):
        raise ValueError("Invalid labels")
    return dict(observable=outcome is not None,outcome=outcome,
        probability_support=outcome is not None,
        selection_support=outcome is not None and all(r["state"]!="warmup" for r in (p2,p3)),
        selected2=p2["state"]=="selected",selected3=p3["state"]=="selected",
        p2=p2["p_inf"],p3=p3["p_inf"])


def metrics(rows):
    p=[r for r in rows if r["probability_support"]]
    s=[r for r in rows if r["selection_support"]]
    def mean(v):
        return sum(v)/len(v) if v else None
    return dict(n_probability=len(p),n_selection=len(s),
        prevalence=mean([r["outcome"][0] for r in s]),
        ppv2=mean([r["outcome"][0] for r in s if r["selected2"]]),
        ppv3=mean([r["outcome"][0] for r in s if r["selected3"]]),
        brier2=mean([(r["p2"]-r["outcome"][0])**2 for r in p]),
        brier3=mean([(r["p3"]-r["outcome"][0])**2 for r in p]))
