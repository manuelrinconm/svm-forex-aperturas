"""R17.3-C1: causal walk-forward RAW15 directional classification, no C122 predictions."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='2'
import argparse,hashlib,json,warnings,unittest
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.neural_network import MLPClassifier
from sklearn.exceptions import ConvergenceWarning
DATA_SHA='e134a158574892f4639e669bcafcb630b1d234c9baa457f781521bdab5361782'
YEARS=range(2020,2025)
GOALS=[10,20,30,40];PHASES=['TK','TK+LD','LD','LD+NY','NY']
NAMES=['PHASE_2006','LAST15_2006','RAW225_2006','RAW225_2016']
CLASSES=['NONE','UP','DOWN'];M=60_000_000_000
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):
    if sha(p)!=DATA_SHA:raise ValueError('input SHA mismatch')
    with np.load(p,allow_pickle=False) as f:d={k:f[k] for k in f.files}
    if d['X'].shape!=(24262,15,15) or d['Y'].shape!=(24262,4) or d['goals'].tolist()!=GOALS or d['labels'].tolist()!=CLASSES+['AMBIGUOUS']:raise ValueError('shape/schema')
    if len(set(zip(d['start'],d['end'])))!=24262 or (np.diff(d['start'])<=0).any() or (d['end']<=d['start']).any():raise ValueError('phase clock')
    if (d['start'][1:]<d['end'][:-1]).any() or not np.all((d['year']>=2006)&(d['year']<=2024)) or not set(d['phase'])<=set(PHASES):raise ValueError('cohort')
    if not np.array_equal(pd.to_datetime(d['start'],utc=True).year.to_numpy(),d['year']):raise ValueError('year')
    if not np.isin(d['Y'],[0,1,2,3]).all() or d['archived'].sum()!=11237 or (d['archived']&(d['year']>=2020)).sum()!=6449:raise ValueError('labels/archive')
    has=np.isfinite(d['X']).all((1,2))
    if has.sum()!=23253 or (np.isfinite(d['X']).any((1,2))!=has).any():raise ValueError('image mask')
    return d,has
def frequency(y,ph,tr,te):
    z=np.zeros((len(te),3))
    for j in range(len(PHASES)):
        n=np.bincount(y[tr][ph[tr]==j],minlength=3)+1
        z[ph[te]==j]=n/n.sum()
    return z
def scaled(X,tr,te):
    # Per-characteristic moments from *training windows* only; same scaling for LAST and RAW.
    a=X[tr].astype(np.float64);mu=a.mean((0,1));s=a.std((0,1));s[s<1e-12]=1
    return np.clip((a-mu)/s,-8,8),np.clip((X[te].astype(np.float64)-mu)/s,-8,8)
def neural(X,phase,y,tr,te,last):
    if not len(te):return np.empty((0,3))
    a,b=scaled(X,tr,te)
    def rows(v,i):return np.c_[v[:,-1,:] if last else v.reshape(len(v),225),np.eye(5)[phase[i]]]
    a=rows(a,tr);b=rows(b,te);labels=y[tr]
    if np.unique(labels).tolist()!=[0,1,2]:raise ValueError('missing training class')
    clf=MLPClassifier(hidden_layer_sizes=(32,),activation='relu',solver='adam',alpha=.01,batch_size=128,
                      learning_rate_init=.001,max_iter=40,tol=0.,n_iter_no_change=41,shuffle=True,
                      random_state=173,early_stopping=False)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',ConvergenceWarning)
        clf.fit(a,labels)
    p=clf.predict_proba(b)
    if clf.n_iter_!=40 or clf.classes_.tolist()!=[0,1,2] or not np.isfinite(p).all():raise ValueError('fit')
    return p
def brier(p,y):
    # Multiclass sum Brier; no divide by 3.
    return ((p-np.eye(3)[y])**2).sum(1)
def dir_brier(p,y):
    a=p[:,1:];s=a.sum(1);pr=np.divide(a[:,0],s,out=np.full(len(p),.5),where=s>0)
    return (pr-(y==1))**2
def metrics(p,y):
    if len(y)==0:return None
    valid=y!=0;pred=p.argmax(1)
    return dict(n=len(y),brier=float(brier(p,y).mean()),
        logloss=float(-np.log(np.maximum(p[np.arange(len(y)),y],1e-15)).mean()),
        accuracy=float((pred==y).mean()),
        recall=[float((pred[y==c]==c).mean()) if np.any(y==c) else None for c in range(3)],
        dir_n=int(valid.sum()),dir_brier=float(dir_brier(p[valid],y[valid]).mean()) if valid.any() else None,
        dir_accuracy=float(((p[valid,1]>=p[valid,2])==(y[valid]==1)).mean()) if valid.any() else None)
def ci(a,b,year,start):
    # One paired loss per phase (average of its determinate goal labels).
    rng=np.random.default_rng(173);tot=np.zeros((10000,2));week=7*1440*M
    monday=pd.Timestamp('1970-01-05',tz='UTC').value
    for v in YEARS:
        ix=year==v;w=(start[ix]-monday)//week;w-=w.min();W=int(w.max())+1
        agg=np.zeros((W,2));np.add.at(agg,w,np.c_[a[ix],b[ix]])
        ids=((rng.integers(W,size=(10000,(W+3)//4,1))+np.arange(4))%W).reshape(10000,-1)[:,:W]
        tot+=agg[ids].sum(1)
    if (tot[:,1]<=0).any():raise ValueError('bootstrap denominator')
    return np.quantile(1-tot[:,0]/tot[:,1],[.025,.975]).tolist()
def evaluate(d,has):
    phase=np.array([PHASES.index(v) for v in d['phase']]);X=d['X'];Y=d['Y']
    te=np.flatnonzero(d['archived']&(d['year']>=2020))
    P={k:np.full((len(te),4,3),np.nan) for k in NAMES};counts=[]
    for v in YEARS:
        cutoff=pd.Timestamp(f'{v}-01-01',tz='UTC').value
        loc=np.flatnonzero(d['year'][te]==v);ti=te[loc];good_loc=np.flatnonzero(has[ti]);good=ti[good_loc]
        for j,goal in enumerate(GOALS):
            y=Y[:,j];available=(d['year']<v)&(d['end']<=cutoff)&(y!=3)
            q={}
            for first in [2006,2016]:
                tr=np.flatnonzero(available&(d['year']>=first))
                if len(tr)<100:raise ValueError('training too small')
                q[first]=(tr,tr[has[tr]],frequency(y,phase,tr,ti))
            P['PHASE_2006'][loc,j]=q[2006][2]
            for name,first,last in [('LAST15_2006',2006,True),('RAW225_2006',2006,False),('RAW225_2016',2016,False)]:
                full,img,fallback=q[first]
                P[name][loc,j]=fallback
                P[name][loc[good_loc],j]=neural(X,phase,y,img,good,last)
                counts.append(dict(year=v,goal=goal,model=name,train_all=len(full),train_images=len(img),test=len(ti),test_images=len(good),train_classes=np.bincount(y[img],minlength=3).tolist()))
            print(v,goal,'pips:','train imagens',len(q[2006][1]),'/',len(q[2016][1]),'test',len(ti),flush=True)
    truth=Y[te];known=truth!=3
    valid_phase=known.any(1); eval_phase=te[valid_phase]
    if not valid_phase.any():raise ValueError('no determinate goals')
    for p in P.values():
        if not np.isfinite(p).all() or np.any(p<0) or not np.allclose(p.sum(-1),1,atol=1e-10):raise ValueError('probabilities')
    score={};per_goal={};image_only={};loss={}
    for name,p in P.items():
        score[name]=metrics(p[known],truth[known])
        z=((p-np.eye(4)[truth][:,:,:3])**2).sum(-1)
        loss[name]=(z*known).sum(1)[valid_phase]/known.sum(1)[valid_phase]
        per_goal[name]={str(g):metrics(p[:,j][known[:,j]],truth[:,j][known[:,j]]) for j,g in enumerate(GOALS)}
        complete=known&has[te,None]
        image_only[name]=metrics(p[complete],truth[complete])
        score[name]['phase_mean_brier']=float(loss[name].mean())
    contrasts={}
    for ref in ['LAST15_2006','PHASE_2006','RAW225_2016']:
        a=loss['RAW225_2006'];b=loss[ref];r=float(1-a.mean()/b.mean())
        annual={str(v):float(1-a[d['year'][eval_phase]==v].mean()/b[d['year'][eval_phase]==v].mean()) for v in YEARS}
        inter=ci(a,b,d['year'][eval_phase],d['start'][eval_phase])
        contrasts[ref]=dict(reduction=r,ci95=inter,annual=annual)
    r=contrasts['LAST15_2006'];candidate=score['RAW225_2006'];base=score['LAST15_2006']
    # One primary contrast; other contrasts descriptive. Direction safeguard.
    gate=dict(reduction_ge_1pct=r['reduction']>=.01,ci_lower_positive=r['ci95'][0]>0,
        favorable_4_of_5=sum(v>0 for v in r['annual'].values())>=4,
        better_than_phase=contrasts['PHASE_2006']['reduction']>0,
        direction_not_worse=candidate['dir_brier']<=base['dir_brier'])
    status='EXPLORATORY_PASS' if all(gate.values()) else 'NO_PASS'
    result=dict(stage='R17.3-C1',status=status,source_sha256=DATA_SHA,phases=len(te),
        image_phases=int(has[te].sum()),all_goals_ambiguous_phases=int((~valid_phase).sum()),ambiguous_by_goal={str(g):int((~known[:,j]).sum()) for j,g in enumerate(GOALS)},
        coverage_by_year={str(v):dict(phases=int((d['year'][te]==v).sum()),images=int((has[te]&(d['year'][te]==v)).sum())) for v in YEARS},
        gates=gate,contrasts=contrasts,metrics=score,per_goal=per_goal,image_only=image_only,
        train_counts=counts,versions={'numpy':np.__version__,'pandas':pd.__version__,'sklearn':sklearn.__version__},
        holdout_accessed=False)
    return result,te,P
class Tests(unittest.TestCase):
    def test_freq(self):
        y=np.array([0,1,1,2]);p=np.array([0,0,1,1]);r=frequency(y,p,np.arange(4),np.arange(4))
        self.assertTrue(np.allclose(r[0],[.4,.4,.2]));self.assertTrue(np.allclose(r.sum(1),1))
    def test_scale_no_future(self):
        x=np.arange(4*225,dtype=float).reshape(4,15,15);a,b=scaled(x,np.array([0,1]),np.array([2,3]))
        x[2:]*=100;a2,b2=scaled(x,np.array([0,1]),np.array([2,3]))
        np.testing.assert_array_equal(a,a2);self.assertTrue(np.isfinite(b2).all())
    def test_scores(self):
        y=np.array([0,1,2]);p=np.eye(3)[y];self.assertEqual(metrics(p,y)['brier'],0)
        self.assertEqual(metrics(p,y)['dir_accuracy'],1)
    def test_ci(self):
        year=np.repeat(list(YEARS),12);t=np.concatenate([pd.Timestamp(f'{v}-01-01',tz='UTC').value+np.arange(12)*7*1440*M for v in YEARS])
        np.testing.assert_allclose(ci(np.ones(60)*.9,np.ones(60),year,t),[.1,.1])
    def test_model(self):
        z=np.random.default_rng(31);X=z.normal(size=(160,15,15));y=np.arange(160)%3;p=np.arange(160)%5
        for last in (True,False):
            a=neural(X,p,y,np.arange(150),np.arange(150,160),last)
            self.assertEqual(a.shape,(10,3));self.assertTrue(np.allclose(a.sum(1),1))
    def test_full_synthetic(self):
        # Small full walk-forward verifies joins, fallback, ambiguities, outputs and gates.
        z=np.random.default_rng(10);years=np.repeat(np.arange(2016,2025),35);n=len(years)
        t=np.concatenate([pd.Timestamp(f'{v}-01-02',tz='UTC').value+np.arange(35)*1440*M for v in range(2016,2025)])
        X=z.normal(size=(n,15,15));y=np.tile(np.arange(n)%3,(4,1)).T.copy();y[::19,0]=3;y[::53,:]=3
        mask=np.arange(n)%17!=0;X[~mask]=np.nan
        d={'X':X,'Y':y,'year':years,'start':t,'end':t+60*M,'phase':np.array(PHASES)[np.arange(n)%5],'archived':np.ones(n,bool)}
        result,ix,p=evaluate(d,mask)
        self.assertEqual(len(ix),175);self.assertTrue(np.allclose(p['RAW225_2006'][~mask[ix]],p['PHASE_2006'][~mask[ix]]))
        self.assertEqual(result['phases'],175)
def main():
    a=argparse.ArgumentParser();a.add_argument('--self-test',action='store_true');a.add_argument('--input',type=Path);a.add_argument('--out',type=Path);a.add_argument('--execute',action='store_true');q=a.parse_args()
    if q.self_test:
        unittest.main(argv=['entrenar_raw.py'],verbosity=2);return
    if not q.execute or not q.input or not q.out or q.out.exists():a.error('explicit --execute, input, new output required')
    d,has=load(q.input);result,te,P=evaluate(d,has)
    q.out.mkdir(parents=True)
    f=q.out/'predicciones_RAW_OOF.npz'
    np.savez_compressed(f,start=d['start'][te],end=d['end'][te],year=d['year'][te],phase=d['phase'][te],
        image=has[te],Y=d['Y'][te],goals=d['goals'],labels=d['labels'],**P)
    result['prediction_sha256']=sha(f);result['script_sha256']=sha(Path(__file__))
    (q.out/'informe_R17_3_C1.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ['stage','status','phases','image_phases','ambiguous_by_goal','coverage_by_year','gates','contrasts','metrics','per_goal','prediction_sha256']},indent=2),flush=True)
    print('Informe:',q.out/'informe_R17_3_C1.json',flush=True)
if __name__=='__main__':main()
