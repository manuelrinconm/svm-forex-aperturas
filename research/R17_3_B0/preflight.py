"""R17.3-B0: exact archived detector receipts, independent labels and image join. No fitting."""
import argparse,hashlib,json,unittest
from collections import defaultdict,deque
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
import io

M=60_000_000_000
ZIP_SHA="4d50f1179beba9dfb7a60c80c7ea0d4aca76056e7073f0ce927094c79746f85a"
REPLAY_SHA="3893a6b69392a0ef26c0529e74aa95c28156e6609719a7c24ef1df7082f22248"
T_SHA="30694def1b79eea2112b454e585b1fc70b72465657ada57f6ef633bc357212c4"
B_SHA="607c880051ccadb112eaf349678faeb163599f92c309f3ac2056bec0008e5afa"
REF_SHA="0fd3aaa6d3f39fc555e0478c582822b072350214d9f1b71e99683843f999542e"
RAW_SHA="c5298c582bd120810d869a98a0f7afc6ff8fbf3ae3bdc05719ce7850044cd385"
R50_SHA="a60ecfcb93b1ae9fdaeae552d0968109dbdf6d8efc91036a04c6474a4de15f42"
GOALS=(10,20,30,40)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(p,w):
 if sha(p)!=w:raise ValueError("SHA "+str(p))
def decide(b,side,goal):
 """Return eligibility from 5 closed bars and first-hit label bounds from phase open."""
 x=(b-b[0,0])*(1 if side=="U" else -1);target=goal*10;adverse=goal*2
 p=x[:5];pending=int(p.max())<target
 remaining=target-int(p[-1,3])
 allowed=bool(pending and p.min()>=-adverse and remaining>=100)
 hits=np.flatnonzero(x.max(1)>=target)
 safe=possible=False
 if len(hits) and hits[0]>=5:
  i=int(hits[0]); lo=max(0,int(-x[:i].min(initial=0)),int(-x[i,0]))
  hi=lo if x[i,0]>=target else max(lo,int(-x[i].min()))
  safe=hi<=adverse;possible=lo<=adverse
 return allowed,remaining/10,int(safe),int(possible)
def class_label(u,d):
 # u/d each (allowed, remaining, safe, possible)
 if not (u[0] or d[0]):raise ValueError("no eligible side")
 us,up=(u[2],u[3]) if u[0] else (0,0)
 ds,dp=(d[2],d[3]) if d[0] else (0,0)
 if us and ds:raise ValueError("both sides securely hit, impossible")
 if us and not dp:return "UP"
 if ds and not up:return "DOWN"
 if not up and not dp:return "NONE"
 return "AMBIGUOUS"
def thresholds(replay):
 hist=defaultdict(lambda:deque(maxlen=252)); err=0.; count=0
 for z in replay.itertuples(index=False):
  h=hist[(z.phase,z.model)]; expected=float(np.quantile(h,.8)) if len(h)>=63 else np.nan
  if np.isnan(expected)!=np.isnan(z.threshold):raise ValueError("threshold warmup")
  if np.isfinite(expected):
   err=max(err,abs(expected-z.threshold))
   if abs(expected-z.threshold)>1e-12:raise ValueError("threshold parity")
  if bool(z.selected)!=bool(np.isfinite(expected) and z.p>expected):raise ValueError("selection")
  h.append(z.p);count+=1
 return count,err
def run(zip_path,root,ref,raw,out):
 tp=root/"R12_2/tmp/t.npy"; bp=root/"R12_2/tmp/b.npy"; pp=root/"R09_distribucion/resultados/predicciones.csv"
 for p,w in [(zip_path,ZIP_SHA),(tp,T_SHA),(bp,B_SHA),(ref,REF_SHA),(raw,RAW_SHA),(pp,R50_SHA)]:verify(p,w)
 with ZipFile(zip_path) as z:
  c=0
  for ln in z.read("SHA256SUMS").decode().splitlines():
   w,n=ln.split(maxsplit=1)
   if hashlib.sha256(z.read(n)).hexdigest()!=w:raise ValueError("archive member "+n)
   c+=1
  if c!=12:raise ValueError("manifest member count")
  rb=z.read("resultados/replay.csv")
  if hashlib.sha256(rb).hexdigest()!=REPLAY_SHA:raise ValueError("replay hash")
  d=pd.read_csv(io.BytesIO(rb),float_precision="round_trip")
 if len(d)!=19264 or d.duplicated(["row_id","model"]).any() or not d.year.between(2020,2024).all():raise ValueError("replay cohort")
 if not d.row_id.is_monotonic_increasing:raise ValueError("chronology")
 n,err=thresholds(d)
 print("Paridad umbrales",n,err,flush=True)
 with np.load(ref,allow_pickle=False) as f:r={k:f[k] for k in ("row_id","year","phase","start","duration","phase_sha")}
 with np.load(raw,allow_pickle=False) as f:
  if not np.array_equal(f["row_id"],r["row_id"]):raise ValueError("image row ID mismatch")
  X=f["X"]
 if X.shape!=(11237,4,15,15):raise ValueError("image tensor shape")
 image=np.isfinite(X[:,0]).all((1,2))
 t=np.load(tp,mmap_mode="r");b=np.load(bp,mmap_mode="r")
 if t.shape!=(3367239,) or b.shape!=(3367239,4) or t[-1]>=pd.Timestamp("2025-01-01",tz="UTC").value:raise ValueError("historical source")
 ids={int(v):i for i,v in enumerate(r["row_id"])};cache={};outrows=[];phase_parity=0
 for key,rows in d.groupby("row_id",sort=False):
  i=ids[key]; start=int(r["start"][i]);dur=int(r["duration"][i]); j=np.searchsorted(t,start);k=j+dur
  bb=b[j:k]
  if not np.array_equal(t[j:k],start+np.arange(dur)*M):raise ValueError("phase continuity")
  if hashlib.sha256(np.asarray(bb,dtype="<i8",order="C").tobytes()).hexdigest().encode()!=r["phase_sha"][i]:raise ValueError("phase content")
  phase_parity+=1
  for z in rows.itertuples(index=False):
   if z.year!=r["year"][i] or z.phase!=r["phase"][i] or z.goal not in GOALS:raise ValueError("metadata")
   a=decide(bb,z.side,z.goal)
   if not a[0] or abs(a[1]-z.remaining)>1e-10 or a[2]!=z.y or a[3]!=z.y_possible:raise ValueError(f"label/eligibility parity {key}")
   if z.model=="HIST_TRAY" and z.selected:
    u=decide(bb,"U",z.goal);dn=decide(bb,"D",z.goal)
    outrows.append(dict(row_id=int(key),year=int(z.year),phase=z.phase,goal=int(z.goal),original_side=z.side,p_original=float(z.p),remaining_original=float(z.remaining),
      eligible_up=bool(u[0]),eligible_down=bool(dn[0]),remaining_up=float(u[1]),remaining_down=float(dn[1]),
      safe_up=u[2],possible_up=u[3],safe_down=dn[2],possible_down=dn[3],
      image=bool(image[i]),label=class_label(u,dn),original_secure=int(z.y),original_possible=int(z.y_possible)))
 f=pd.DataFrame(outrows)
 a=f[f.year>=2021];o=a[a.image];both=o[o.eligible_up&o.eligible_down]
 if len(a)!=937 or a.original_secure.sum()!=360:raise ValueError("frozen selection count")
 scale=d[(d.year>=2021)&(d.model=="SCALE64")&d.selected]
 if len(scale)!=925 or scale.y.sum()!=314:raise ValueError("scale count")
 def counts(q):
  return dict(n=len(q),image=int(q.image.sum()),both=int((q.eligible_up&q.eligible_down).sum()),both_image=int((q.eligible_up&q.eligible_down&q.image).sum()),
              labels={k:int((q.label==k).sum()) for k in ["UP","DOWN","NONE","AMBIGUOUS"]})
 # Fixed all goals on 2016-19 eligible images: count potential training labels without gate. No fitting.
 trainrows=[]; train_phase=0
 for i in np.flatnonzero((r["year"]<=2019)&image):
  start=int(r["start"][i]);dur=int(r["duration"][i]);j=np.searchsorted(t,start);bb=b[j:j+dur]
  if not np.array_equal(t[j:j+dur],start+np.arange(dur)*M) or hashlib.sha256(np.asarray(bb,dtype="<i8",order="C").tobytes()).hexdigest().encode()!=r["phase_sha"][i]:raise ValueError("train phase")
  train_phase+=1
  for g in GOALS:
   u=decide(bb,"U",g);v=decide(bb,"D",g)
   if u[0] and v[0]:
    trainrows.append(dict(row_id=int(r["row_id"][i]),year=int(r["year"][i]),phase=str(r["phase"][i]),goal=g,label=class_label(u,v),remaining_up=u[1],remaining_down=v[1]))
 train=pd.DataFrame(trainrows)
 result={"stage":"R17.3-B0","status":"INVENTORY_COMPLETE_NO_MODEL_FIT","archive_member_hashes":c,"receipt_rows_verified":n,"threshold_error_max":err,"replay_phase_parity":phase_parity,
    "historical_gate_2021_24":{"selected":len(a),"historical_secure":int(a.original_secure.sum()),"scale_selected":len(scale),"scale_secure":int(scale.y.sum()),
    "all":counts(a),"images":counts(o),"both_images":counts(both),
    "by_year":{str(y):counts(q) for y,q in a.groupby("year")},
    "both_images_by_year":{str(y):counts(q) for y,q in both.groupby("year")},
    "both_images_by_goal":{str(y):counts(q) for y,q in both.groupby("goal")}},
    "warmup_2020_selected":counts(f[f.year==2020]),
    "potential_ungated_train_2016_19":{"source_phases":train_phase,"both_side_phase_goal_rows":len(train),"distinct_phases":int(train.row_id.nunique()),"labels":dict((str(k),int(v)) for k,v in train.label.value_counts().items()),
    "valid_distinct_phases":int(train[train.label.isin(["UP","DOWN"])].row_id.nunique())},
    "warning":"No independent recalculation of HIST_TRAY candidate probabilities/argmax: archived replay was validated R14.5; rechecked all archived chosen labels, eligibility and rolling thresholds. No model fit, no 2025-26."}
 out.mkdir(exist_ok=False,parents=True)
 f.to_csv(out/"detected_candidates.csv",index=False);train.to_csv(out/"potential_train.csv",index=False)
 (out/"informe_R17_3_B0.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
 print(json.dumps(result,indent=2))
class Tests(unittest.TestCase):
 def test_clean_up(self):
  b=np.array([[100,105,98,102]]*5+[[102,300,90,300]])
  u=decide(b,"U",20);d=decide(b,"D",20);self.assertEqual(u,(True,19.8,1,1));self.assertEqual(class_label(u,d),"UP")
 def test_ambiguous(self):
  b=np.array([[100,105,98,102]]*5+[[102,300,0,300]])
  u=decide(b,"U",20); d=decide(b,"D",20); self.assertEqual((u[2],u[3]),(0,1));self.assertEqual(class_label(u,d),"AMBIGUOUS")
 def test_invalid(self):
  b=np.array([[100,105,98,102]]*5+[[102,105,90,101]])
  self.assertEqual(class_label(decide(b,"U",20),decide(b,"D",20)),"NONE")
 def test_threshold(self):
  z=pd.DataFrame([dict(phase="TK",model="HIST_TRAY",p=.5,threshold=np.nan if i<63 else .5,selected=False) for i in range(66)])
  self.assertEqual(thresholds(z),(66,0.))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--archive",type=Path);p.add_argument("--root",type=Path);p.add_argument("--ref",type=Path);p.add_argument("--raw",type=Path);p.add_argument("--out",type=Path);p.add_argument("--execute",action="store_true");a=p.parse_args()
 if a.self_test:unittest.main(argv=["preflight"],verbosity=2)
 elif a.execute and all((a.archive,a.root,a.ref,a.raw,a.out)):run(a.archive,a.root,a.ref,a.raw,a.out)
 else:p.error("paths and --execute required")
