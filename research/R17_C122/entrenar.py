"""Annual walk-forward C122 comparison, 2006 vs 2016 initial history; no holdout."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='2'
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor

Q=np.array([.10,.25,.50,.75,.90]); YEARS=range(2020,2025)
PARAM=dict(max_iter=80,learning_rate=.06,max_leaf_nodes=15,min_samples_leaf=45,l2_regularization=2.,early_stopping=False,random_state=67)
REF_SHA='b3af3d486dbe7725e7cf89a8311061e20e9daa7da7fa59b4241bbbccc269c331'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(y,p):
 err=y[:,None]-p
 return np.maximum(Q*err,(Q-1)*err).mean(1)
def stats(y,p):
 return dict(n=len(y),pinball=float(pin(y,p).mean()),mae_P50=float(abs(y-p[:,2]).mean()),coverage80=float(((y>=p[:,0])&(y<=p[:,-1])).mean()),width80=float((p[:,-1]-p[:,0]).mean()),coverage_quantiles=(y[:,None]<=p).mean(0).tolist())
def ci(a,b,year,start):
 rng=np.random.default_rng(67);nr=5000;tot=np.zeros((nr,2));wk=7*86400*10**9
 monday=pd.Timestamp('1970-01-05',tz='UTC').value
 for y in YEARS:
  ix=year==y;w=(start[ix]-monday)//wk;w=w-w.min();W=int(w.max())+1
  agg=np.zeros((W,2));np.add.at(agg,w,np.c_[a[ix],b[ix]])
  ids=((rng.integers(W,size=(nr,(W+3)//4,1))+np.arange(4))%W).reshape(nr,-1)[:,:W]
  tot+=agg[ids].sum(1)
 if np.any(tot[:,1]<=0):raise ValueError('bootstrap denominator')
 return np.quantile(1-tot[:,0]/tot[:,1],[.025,.975]).tolist()
def main():
 p=argparse.ArgumentParser();p.add_argument('--prepared',required=True,type=Path);p.add_argument('--reference',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--execute',action='store_true');a=p.parse_args()
 if not a.execute or a.out.exists():p.error('explicit --execute and new output required')
 report=json.loads((a.prepared/'informe_C122_A.json').read_text())
 f=a.prepared/'C122_dataset.npz'
 if report['status']!='FEATURES_PREPARED_NO_TRAINING' or report['source_first_year']!=2006 or report['feature_count']!=122 or report['comparison']['phases_exact']!=11237 or report['comparison']['range_equal']!=11237 or sha(f)!=report['dataset_sha256'] or sha(a.reference)!=REF_SHA:raise ValueError('preflight not passed: no training')
 with np.load(f,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 with np.load(a.reference,allow_pickle=False) as z:r={k:z[k] for k in z.files}
 if not np.array_equal(d['names'],r['names']) or np.any((d['year']<2006)|(d['year']>2024)) or np.any(d['end'][:-1]>d['start'][1:]):raise ValueError('dataset')
 X=d['X'];atr=d['atr'];R=d['R'];y=R/atr;year=d['year']
 if not np.isfinite(atr).all() or np.any(atr<=0) or not np.isfinite(R).all() or np.any(R<0) or np.isinf(X).any():raise ValueError('values')
 # Evaluate precisely the archived 6449 phases in both branches, same expanded-source features.
 key={(int(s),int(e)):i for i,(s,e) in enumerate(zip(d['start'],d['end']))}
 iref=np.flatnonzero(r['year']>=2020)
 idx=np.array([key[(int(r['start'][i]),int(r['end'][i]))] for i in iref])
 if len(idx)!=6449 or not np.allclose(R[idx],r['R'][iref],rtol=0,atol=1e-9) or not np.array_equal(year[idx],r['year'][iref]):raise ValueError('common test')
 pred={k:np.full((len(idx),5),np.nan) for k in ['C122_2016','C122_2006']};train_counts={}
 for v in YEARS:
  cut=pd.Timestamp(f'{v}-01-01',tz='UTC').value;te=np.flatnonzero(year[idx]==v)
  train_counts[str(v)]={}
  for name,first in [('C122_2016',2016),('C122_2006',2006)]:
   tr=np.flatnonzero((year>=first)&(year<v)&(d['end']<=cut))
   if len(tr)<100 or not len(te):raise ValueError('train/test')
   train_counts[str(v)][name]=len(tr)
   q=[]
   for level in Q:
    model=HistGradientBoostingRegressor(loss='quantile',quantile=level,**PARAM)
    model.fit(X[tr],y[tr],sample_weight=atr[tr]/atr[tr].mean())
    q.append(model.predict(X[idx[te]])*atr[idx[te]])
   pred[name][te]=np.sort(np.maximum(np.column_stack(q),0),axis=1)
   print(v,name,'train',len(tr),'test',len(te),flush=True)
 # Archive reference is C122 RAW as generated in historical source; diagnostic, not primary.
 pred['C122_RAW_archived']=r['pred'][iref]
 for x in pred.values():
  if not np.isfinite(x).all() or np.any(x<0) or np.any(np.diff(x,axis=1)<0):raise ValueError('prediction')
 score={k:stats(R[idx],v) for k,v in pred.items()}
 a_loss=pin(R[idx],pred['C122_2006']);b_loss=pin(R[idx],pred['C122_2016'])
 pt=float(1-a_loss.mean()/b_loss.mean());inter=ci(a_loss,b_loss,year[idx],d['start'][idx]);annual={str(v):float(1-a_loss[year[idx]==v].mean()/b_loss[year[idx]==v].mean()) for v in YEARS}
 # One primary comparison; candidate only, no prospective claim.
 passed=bool(pt>=.01 and inter[0]>0 and sum(x>0 for x in annual.values())>=4 and abs(score['C122_2006']['coverage80']-.80)<=abs(score['C122_2016']['coverage80']-.80)+.02)
 result=dict(stage='R17-C122-B',status='EXPLORATORY_PASS' if passed else 'NO_ADOPT',n=len(idx),primary_reduction=pt,ci95=inter,annual_reduction=annual,metrics=score,train_counts=train_counts,versions={'numpy':np.__version__,'pandas':pd.__version__,'sklearn':sklearn.__version__},dataset_sha256=sha(f),holdout_accessed=False)
 a.out.mkdir(parents=True)
 (a.out/'informe_C122_B.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
 rows=[]
 for k,x in pred.items():
  v=pd.DataFrame(x,columns=['P10','P25','P50','P75','P90']);v['start']=d['start'][idx];v['end']=d['end'][idx];v['year']=year[idx];v['model']=k;rows.append(v)
 pd.concat(rows,ignore_index=True).to_csv(a.out/'predicciones_OOF.csv.gz',index=False,compression='gzip')
 print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
