"""R17-C122-A: causal C122 features from EURUSD M1, expansion inventory only."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='2'
import argparse, hashlib, json, unittest
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from collections import defaultdict, deque
import numpy as np
import pandas as pd
from scipy.signal import lfilter

M=60_000_000_000
PHASES=['TK','TK+LD','LD','LD+NY','NY']
REF_SHA='b3af3d486dbe7725e7cf89a8311061e20e9daa7da7fa59b4241bbbccc269c331'
PANEL_SHA='31b11fa923c5814efd700dc85bddb250b6d639ca839672288cfb31aaa0e720d0'
T_SHA='30694def1b79eea2112b454e585b1fc70b72465657ada57f6ef633bc357212c4'
B_SHA='607c880051ccadb112eaf349678faeb163599f92c309f3ac2056bec0008e5afa'
OHLC=[f'EURUSD_bid_{v}' for v in ['open','high','low','close']]

def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def expect(p,w):
 if sha(p)!=w:raise ValueError(f'SHA mismatch {p}')
def panel(root):
 p=root/'informe_A4P.json';expect(p,PANEL_SHA);r=json.loads(p.read_text())
 if r['status']!='COMPLETE_PROVISIONAL' or r['timezone']!='EET_CIVIL_EU_PROVISIONAL':raise ValueError('panel state')
 parts={x['file']:x for x in r['partitions']}
 ts=[];bb=[]
 for y in range(2006,2025):
  n=f'panel_{y}.csv.gz';a=parts[n];p=root/n;expect(p,a['sha256'])
  if p.stat().st_size!=a['bytes']:raise ValueError('size')
  d=pd.read_csv(p,usecols=['timestamp_utc']+OHLC,dtype={k:'float64' for k in OHLC})
  if len(d)!=a['minutes']:raise ValueError('count')
  t=pd.to_datetime(d.timestamp_utc,format='%Y-%m-%d %H:%M:%SZ',utc=True)
  if not (t.dt.year==y).all():raise ValueError('year')
  t=t.to_numpy(dtype='datetime64[ns]').astype(np.int64);v=d[OHLC].to_numpy()
  complete=np.isfinite(v).all(1);empty=np.isnan(v).all(1)
  if not (complete|empty).all():raise ValueError('partial feed')
  t=t[complete];v=v[complete]*100000;z=np.rint(v)
  if np.any(abs(v-z)>1e-6):raise ValueError('tick grammar')
  b=z.astype(np.int64)
  if np.any(b<=0) or np.any(b[:,1]<np.maximum(b[:,0],b[:,3])) or np.any(b[:,2]>np.minimum(b[:,0],b[:,3])):raise ValueError('OHLC')
  if np.any(np.diff(t)<=0) or np.any(t%M):raise ValueError('clock')
  ts.append(t);bb.append(b)
  print('Panel',y,len(t),flush=True)
 t=np.concatenate(ts);b=np.concatenate(bb)
 if np.any(np.diff(t)<=0):raise ValueError('global clock')
 return t,b
def ratio(a,b):
 return np.divide(a,b,out=np.full(np.shape(a),np.nan,dtype=float),where=np.isfinite(b)&(np.abs(b)>1e-12))
def med(a):
 a=a[np.isfinite(a)];return np.median(a) if len(a) else np.nan
def rma(x,w):
 out=np.full(len(x),np.nan)
 if len(x)<w:return out
 seed=float(x[:w].mean());out[w-1]=seed
 if len(x)>w:out[w:],_=lfilter([1/w],[1,-(1-1/w)],x[w:],zi=[(1-1/w)*seed])
 return out
def bounds(day):
 def u(h,z):
  return pd.Timestamp(datetime(day.year,day.month,day.day,h,tzinfo=ZoneInfo(z))).tz_convert('UTC').value
 a=[u(9,'Asia/Tokyo'),u(8,'Europe/London'),u(18,'Asia/Tokyo'),u(8,'America/New_York'),u(17,'Europe/London'),u(17,'America/New_York')]
 if not all(x<y for x,y in zip(a,a[1:])):raise ValueError('calendar')
 return a
def agenda(t,b,first,last):
 rows=[];count=defaultdict(lambda:dict(scheduled=0,complete=0,incomplete=0,empty=0))
 for day in pd.bdate_range(f'{first}-01-01',f'{last}-12-31'):
  bd=bounds(day)
  for j,(s,e) in enumerate(zip(bd,bd[1:])):
   y=day.year;d=(e-s)//M;i,k=np.searchsorted(t,[s,e]);n=k-i
   q=count[y];q['scheduled']+=1
   if n!=d:
    q['empty' if n==0 else 'incomplete']+=1;continue
   if t[i]!=s or t[k-1]!=e-M or np.any(np.diff(t[i:k])!=M):raise ValueError('phase continuity')
   q['complete']+=1
   o,h,l,c=b[i:k].T;up=(h.max()-o[0])/10;dn=(o[0]-l.min())/10;R=(h.max()-l.min())/10
   cp=np.r_[o[0],c];dp=np.diff(cp)/10;rv=np.sqrt(np.sum(dp**2))
   rows.append(dict(year=y,phase=PHASES[j],start=s,end=e,duration=d,up=up,down=dn,R=R,
     phase_rv=rv,phase_rvlog=1e4*np.sqrt(np.sum(np.diff(np.log(cp.astype(float)))**2)),phase_net=(c[-1]-o[0])/10,
     phase_eff=abs(c[-1]-o[0])/10/max(.1,np.abs(dp).sum()),phase_meanbar=(h-l).mean()/10,phase_norm_R=R/np.sqrt(n),phase_norm_RV=rv/np.sqrt(n),
     scheduled_id=(np.busday_count(f'{first}-01-01',day.strftime('%Y-%m-%d'))*5+j)))
 z=pd.DataFrame(rows);z['row_id']=z.pop('scheduled_id').astype(int)
 return z,dict(count)
def complete_tf(t,b,tf):
 k=t//(tf*M);a=np.r_[0,np.flatnonzero(np.diff(k))+1];j=np.r_[a[1:],len(t)]
 m=(j-a==tf)&(t[a]%(tf*M)==0)&(t[j-1]-t[a]==(tf-1)*M);a=a[m];j=j[m]
 idx=a[:,None]+np.arange(tf);h=b[idx,1].max(1);l=b[idx,2].min(1);del idx
 return t[a],b[a,0],h,l,b[j-1,3]
def indicators(st,o,h,l,c,tf):
 prev=np.r_[o[0],c[:-1]]
 adj=np.r_[False,np.diff(st)==tf*M]
 tr=np.maximum.reduce([h-l,abs(h-np.where(adj,prev,o)),abs(l-np.where(adj,prev,o))])/10
 local14=np.full(len(st),np.nan);local56=local14.copy()
 br=np.r_[0,np.flatnonzero(~adj[1:])+1,len(st)]
 for i,j in zip(br[:-1],br[1:]):
  local14[i:j]=rma(tr[i:j],14);local56[i:j]=rma(tr[i:j],56)
 at={w:rma(tr,w) for w in [5,10,14,28,56,112,224]}
 v={f'v{tf}_atr{w}':at[w] for w in [5,10,28,112,224]}
 for a,b in [(5,28),(10,56),(14,112),(28,224),(56,224)]:v[f'v{tf}_ratio_{a}_{b}']=ratio(at[a],at[b])
 v[f'v{tf}_accel14_3']=ratio(at[14],pd.Series(at[14]).shift(3).to_numpy())
 v[f'v{tf}_accel56_12']=ratio(at[56],pd.Series(at[56]).shift(12).to_numpy())
 v[f'v{tf}_span_112']=pd.Series(st).diff(111).to_numpy()/M/(111*tf)
 v[f'v{tf}_gap_frac_112']=1-pd.Series(adj.astype(float)).rolling(112).mean().to_numpy()
 v.update({f'i{tf}_atr14':local14,f'i{tf}_atr56':local56,f'i{tf}_atr_ratio':ratio(local14,local56)})
 return v
def extract(t,b,first,last,names):
 z,cnt=agenda(t,b,first,last)
 s=z.start.to_numpy();e=z.end.to_numpy();P=z.phase.to_numpy();D=z.duration.to_numpy();R=z.R.to_numpy();RV=z.phase_rv.to_numpy()
 dt=pd.to_datetime(s,utc=True);z['weekday']=dt.weekday;z['month']=dt.month;z['hour']=dt.hour
 for p in PHASES:z['cal_'+p.replace('+','_')]=(P==p).astype(int)
 h=defaultdict(lambda:deque(maxlen=252));ref=np.full((len(z),6),np.nan)
 for i in range(len(z)):
  ix=np.array(h[(P[i],D[i])],int)
  if len(ix)>=40:
   if e[ix].max()>s[i]:raise ValueError('future refs')
   a=R[ix];q=np.quantile(a,[.25,.5,.75,.8]);ref[i]=[len(ix),q[1],q[3],q[0],q[2],a.mean()]
  h[(P[i],D[i])].append(i)
 for j,k in enumerate(['ref_n','ref_med','ref_q80','ref_q25','ref_q75','ref_mean']):z[k]=ref[:,j]
 for k in ['duration','up','down','R','phase_rv','phase_rvlog','phase_net','phase_eff','phase_meanbar','phase_norm_R','phase_norm_RV']:z['p1_'+k]=z[k].shift(1)
 z['p1_gap']=(z.start-z.end.shift(1))/M;z['p1_scheduled_distance']=z.row_id-z.row_id.shift(1)
 for tf in [5,15,30,60]:
  z=z.copy()
  st,o,hi,lo,c=complete_tf(t,b,tf);ends=st+tf*M
  v=indicators(st,o,hi,lo,c,tf)
  j=np.searchsorted(ends,s,side='right')-1;ok=j>=0;j=np.maximum(j,0)
  z[f'i{tf}_bar_age']=np.where(ok,(s-ends[j])/M,np.nan)
  for k,val in v.items():z[k]=np.where(ok,val[j],np.nan)
  if tf==15:
   a=v['i15_atr14'];valid=np.flatnonzero(np.isfinite(a)&(a>0))
   j=np.searchsorted(ends[valid],s,side='right')-1;ok=j>=0;k=valid[np.maximum(j,0)]
   z['ATR_anchor']=np.where(ok,a[k],np.nan);z['ATR_anchor_age']=np.where(ok,(s-ends[k])/M,np.nan)
  print('C122 TF',tf,'barras',len(st),flush=True)
 # R06 reads R05 12-digit exported data; preserve that rounding for its derived persistence variables.
 def round12(a):return np.array([float(f'{x:.12g}') for x in a],dtype=float)
 rr=round12(R);rv=round12(RV);A=round12(z.ATR_anchor.to_numpy());Rat=rr/A;ref_med=round12(z.ref_med.to_numpy())
 same_names=['last_R','last_Rnorm','last_R_ATR','last_RVnorm','last_minutes','gap_hours','m3_Rnorm','m5_Rnorm','m20_Rnorm','m60_Rnorm','m5_R_ATR','m20_R_ATR','m5_RVnorm','m20_RVnorm','m5_m20','m20_m60','iqr20','prev_rank20','mean_excess20','mean_excess60']
 vals={k:np.full(len(z),np.nan) for k in same_names};hm=defaultdict(lambda:deque(maxlen=60))
 for i in range(len(z)):
  ix=np.array(hm[P[i]],int)
  if len(ix):
   if e[ix].max()>s[i]:raise ValueError('future same')
   j=ix[-1];rn=rr[ix]/np.sqrt(D[ix]);rvn=rv[ix]/np.sqrt(D[ix])
   for k,v in dict(last_R=rr[j],last_Rnorm=rn[-1],last_R_ATR=Rat[j],last_RVnorm=rvn[-1],last_minutes=D[j],gap_hours=(s[i]-e[j])/M/60).items():vals[k][i]=v
   for w in [3,5,20,60]:
    if len(ix)>=w:vals[f'm{w}_Rnorm'][i]=np.median(rn[-w:])
   for w in [5,20]:
    if len(ix)>=w:vals[f'm{w}_R_ATR'][i]=med(Rat[ix[-w:]]);vals[f'm{w}_RVnorm'][i]=np.median(rvn[-w:])
   if len(ix)>=20:
    v=rn[-20:];vals['iqr20'][i]=np.quantile(v,.75)-np.quantile(v,.25);vals['prev_rank20'][i]=(np.sum(v[:-1]<v[-1])+.5*np.sum(v[:-1]==v[-1])+.5)/20
    vals['mean_excess20'][i]=med(rr[ix[-20:]]/np.maximum(.1,ref_med[ix[-20:]]))
   if len(ix)>=60:vals['mean_excess60'][i]=med(rr[ix[-60:]]/np.maximum(.1,ref_med[ix[-60:]]))
  hm[P[i]].append(i)
 vals['m5_m20']=ratio(vals['m5_Rnorm'],vals['m20_Rnorm']);vals['m20_m60']=ratio(vals['m20_Rnorm'],vals['m60_Rnorm'])
 z=pd.concat([z,pd.DataFrame({'same_'+k:v for k,v in vals.items()})],axis=1)
 keep=z.ref_n.notna()&z.ATR_anchor.gt(0)
 z=z.loc[keep].reset_index(drop=True)
 X=z[names].to_numpy(float)
 if X.shape!=(len(z),122) or np.isinf(X).any():raise ValueError('features')
 for y,q in z.groupby('year'):cnt[int(y)]['eligible']=len(q)
 return z,X,cnt
def audit(z,X,r):
 key={(int(a),int(b)):i for i,(a,b) in enumerate(zip(z.start,z.end))}
 ix=np.array([key.get((int(a),int(b)),-1) for a,b in zip(r['start'],r['end'])])
 mask=ix>=0;y=ix[mask];x=X[y];a=r['X'][mask]
 equal=np.isclose(x,a,rtol=1e-9,atol=1e-9,equal_nan=True)
 target=np.isclose(z.R.to_numpy()[y],r['R'][mask],rtol=0,atol=1e-9)
 atr=np.isclose(z.ATR_anchor.to_numpy()[y],r['atr'][mask],rtol=1e-9,atol=1e-9)
 return dict(phases_exact=int(mask.sum()),expected=len(ix),range_equal=int(target.sum()),atr_equal=int(atr.sum()),feature_equal=int(equal.sum()),feature_total=int(equal.size),feature_mismatch={str(k):int((~equal[:,i]).sum()) for i,k in enumerate(r['names']) if (~equal[:,i]).any()})
def verify_ref(p):
 expect(p,REF_SHA)
 with np.load(p,allow_pickle=False) as f:r={k:f[k] for k in f.files}
 if r['X'].shape!=(11237,122) or len(set(r['names']))!=122 or not np.all((r['year']>=2016)&(r['year']<=2024)):raise ValueError('reference')
 return r
def cli():
 p=argparse.ArgumentParser();p.add_argument('--reference',type=Path,required=True);p.add_argument('--panel',type=Path);p.add_argument('--historical',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--prepare',action='store_true');a=p.parse_args()
 if not a.prepare or bool(a.panel)==bool(a.historical) or a.out.exists():p.error('provide --prepare and exactly one source; new output')
 r=verify_ref(a.reference)
 if a.historical:
  tp=a.historical/'R12_2/tmp/t.npy';bp=a.historical/'R12_2/tmp/b.npy';expect(tp,T_SHA);expect(bp,B_SHA);t=np.load(tp,mmap_mode='r');b=np.load(bp,mmap_mode='r');first=2016
 else:t,b=panel(a.panel);first=2006
 z,X,cnt=extract(t,b,first,2024,r['names'].tolist())
 result={'stage':'R17-C122-A','status':'FEATURES_PREPARED_NO_TRAINING','source_first_year':first,'n':len(z),'feature_count':122,'coverage':cnt,'comparison':audit(z,X,r),'reference_sha256':REF_SHA,'script_sha256':sha(Path(__file__)),'holdout_accessed':False}
 # The historical replay must reproduce original features; expanded run is expected to differ due to pre-2016 context.
 if a.historical and (result['comparison']['phases_exact']!=11237 or result['comparison']['feature_equal']!=result['comparison']['feature_total']):result['status']='HISTORICAL_PARITY_FAILED'
 a.out.mkdir(parents=True)
 np.savez_compressed(a.out/'C122_dataset.npz',X=X,names=r['names'],start=z.start.to_numpy(),end=z.end.to_numpy(),year=z.year.to_numpy(),phase=z.phase.to_numpy(dtype='U8'),duration=z.duration.to_numpy(),R=z.R.to_numpy(),atr=z.ATR_anchor.to_numpy())
 result['dataset_sha256']=sha(a.out/'C122_dataset.npz')
 (a.out/'informe_C122_A.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':cli()
