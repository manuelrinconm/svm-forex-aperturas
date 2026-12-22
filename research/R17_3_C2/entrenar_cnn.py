"""R17.3-C2: factorized multi-goal temporal CNN versus matched last-bar control."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='2'
import argparse,hashlib,json,unittest
from pathlib import Path
import numpy as np
DSHA='e134a158574892f4639e669bcafcb630b1d234c9baa457f781521bdab5361782'
PSHA='f3d6cd4060b126806cb0ec5d0a7530872ad6039d2ecf8e4481bf47e84df3b26e'
YEARS=range(2020,2025);GOALS=[10,20,30,40];PHASES=['TK','TK+LD','LD','LD+NY','NY']
SEED=173;EPOCHS=20;BATCH=256;WEEK=7*24*60*60*10**9
NAMES=['PHASE_C1','LAST15_C1','RAW225_C1','LAST_FACT','CNN_RAW']
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read_npz(p,expected):
    if sha(p)!=expected:raise ValueError(f'SHA mismatch: {p}')
    with np.load(p,allow_pickle=False) as z:return {k:z[k] for k in z.files}
def year_cut(y):
    return int(np.datetime64(f'{y}-01-01','ns').astype(np.int64))
def load(data,prior):
    d=read_npz(data,DSHA);r=read_npz(prior,PSHA)
    if d['X'].shape!=(24262,15,15) or d['Y'].shape!=(24262,4) or d['goals'].tolist()!=GOALS or d['labels'].tolist()!=['NONE','UP','DOWN','AMBIGUOUS']:raise ValueError('data schema')
    if not np.isin(d['Y'],[0,1,2,3]).all() or (np.diff(d['start'])<=0).any() or (d['end']<=d['start']).any() or (d['end'][:-1]>d['start'][1:]).any():raise ValueError('data clock/labels')
    if not np.array_equal(d['start'].astype('datetime64[ns]').astype('datetime64[Y]').astype(int)+1970,d['year']) or not np.all((d['year']>=2006)&(d['year']<=2024)):raise ValueError('calendar')
    has=np.isfinite(d['X']).all((1,2))
    if has.sum()!=23253 or (np.isfinite(d['X']).any((1,2))!=has).any():raise ValueError('image mask')
    if d['archived'].sum()!=11237:raise ValueError('archive')
    te=np.flatnonzero(d['archived']&(d['year']>=2020))
    if len(te)!=6449 or has[te].sum()!=6169:raise ValueError('cohort')
    for k in ['start','end','year','phase','Y']:
        if not np.array_equal(d[k][te],r[k]):raise ValueError('prior join '+k)
    if not np.array_equal(has[te],r['image']) or not np.array_equal(d['goals'],r['goals']) or not np.array_equal(d['labels'],r['labels']):raise ValueError('prior schema')
    for k in ['PHASE_2006','LAST15_2006','RAW225_2006']:
        p=r[k]
        if p.shape!=(6449,4,3) or not np.isfinite(p).all() or np.any(p<0) or not np.allclose(p.sum(-1),1,atol=1e-10):raise ValueError(k)
    return d,r,has,te
def scale(X,tr,te):
    z=X[tr].astype(np.float64);mu=z.mean((0,1));s=z.std((0,1));s[s<1e-12]=1
    return np.clip((z-mu)/s,-8,8).astype(np.float32),np.clip((X[te]-mu)/s,-8,8).astype(np.float32)
def joint(q,r):
    return np.stack([1-q,q*r,q*(1-r)],axis=-1)
def configure_torch():
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
    return torch
def create_model(torch,kind):
    nn=torch.nn
    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.kind=kind
            if kind=='CNN_RAW':
                # Temporal axis is length 15; indicators are channels, not adjacent spatial pixels.
                self.conv=nn.Sequential(nn.Conv1d(15,16,3,padding=1),nn.ReLU(),
                                        nn.Conv1d(16,16,3,padding=1),nn.ReLU())
                width=15+32+5
            elif kind=='LAST_FACT':width=15+5
            else:raise ValueError(kind)
            self.head=nn.Sequential(nn.Linear(width,32),nn.ReLU(),nn.Linear(32,8))
        def forward(self,x,phase):
            last=x[:,-1,:]
            if self.kind=='CNN_RAW':
                z=self.conv(x.transpose(1,2));h=torch.cat((last,z.mean(2),z[:,:,-1],phase),dim=1)
            else:h=torch.cat((last,phase),dim=1)
            return self.head(h).reshape(-1,4,2)
    return Net()
def criterion(torch,logits,y):
    # Equal weight per objective and between heads; mask ambiguous and nonexistent directions.
    known=y!=3;valid=(y==1)|(y==2)
    bce=torch.nn.functional.binary_cross_entropy_with_logits
    a=bce(logits[:,:,0],valid.float(),reduction='none')
    b=bce(logits[:,:,1],(y==1).float(),reduction='none')
    av=(a*known).sum(0)/known.sum(0).clamp_min(1)
    bv=(b*valid).sum(0)/valid.sum(0).clamp_min(1)
    return .5*(av.mean()+bv.mean())
def train(torch,X,phase,Y,tr,te,kind,epochs=EPOCHS,batch=BATCH):
    a,b=scale(X,tr,te)
    torch.manual_seed(SEED)
    model=create_model(torch,kind).cpu()
    opt=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.01)
    ax=torch.from_numpy(a);bx=torch.from_numpy(b)
    ph=torch.from_numpy(np.eye(5,dtype=np.float32)[phase[tr]])
    qh=torch.from_numpy(np.eye(5,dtype=np.float32)[phase[te]])
    target=torch.from_numpy(Y[tr].astype(np.int64))
    generator=torch.Generator(device='cpu');generator.manual_seed(SEED)
    history=[]
    for epoch in range(epochs):
        model.train();order=torch.randperm(len(tr),generator=generator);total=0.
        for i in range(0,len(tr),batch):
            ix=order[i:i+batch]
            opt.zero_grad(set_to_none=True)
            loss=criterion(torch,model(ax[ix],ph[ix]),target[ix])
            if not torch.isfinite(loss):raise ValueError('nonfinite loss')
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
            opt.step();total+=float(loss.detach())*len(ix)
        history.append(total/len(tr))
    model.eval();out=[];outdir=[]
    with torch.no_grad():
        for i in range(0,len(te),batch):
            q=torch.sigmoid(model(bx[i:i+batch],qh[i:i+batch])).double().numpy()
            out.append(joint(q[:,:,0],q[:,:,1]));outdir.append(q[:,:,1])
    return np.concatenate(out),np.concatenate(outdir),history,sum(p.numel() for p in model.parameters())
def directions(p):
    s=p[:,:,1]+p[:,:,2]
    return np.divide(p[:,:,1],s,out=np.full_like(s,.5),where=s>0)
def score(p,Y,D):
    k=Y!=3;v=(Y==1)|(Y==2);chosen=p.argmax(-1)
    z=((p-np.eye(4)[Y][:,:,:3])**2).sum(-1)
    phase=k.any(1);direct=v.any(1)
    glob=(z*k).sum(1)[phase]/k.sum(1)[phase]
    dz=(D-(Y==1))**2
    direc=(dz*v).sum(1)[direct]/v.sum(1)[direct]
    return {'known':int(k.sum()),'valid_direction':int(v.sum()),'phase_global_brier':float(glob.mean()),
        'phase_direction_brier':float(direc.mean()),'row_direction_brier':float(dz[v].mean()),
        'direction_accuracy':float(((D[v]>=.5)==(Y[v]==1)).mean()),'global_accuracy':float((chosen[k]==Y[k]).mean()),
        'recall':[float((chosen[Y==i]==i).mean()) if np.any(Y==i) else None for i in range(3)]},glob,direc,phase,direct
def bootstrap(a,b,yr,t):
    rng=np.random.default_rng(SEED);tot=np.zeros((10000,2))
    base=int(np.datetime64('1970-01-05','ns').astype(np.int64))
    for v in YEARS:
        ix=yr==v
        if not ix.any():raise ValueError('empty evaluation year')
        w=(t[ix]-base)//WEEK;w-=w.min();W=int(w.max())+1
        agg=np.zeros((W,2));np.add.at(agg,w,np.c_[a[ix],b[ix]])
        ids=((rng.integers(W,size=(10000,(W+3)//4,1))+np.arange(4))%W).reshape(10000,-1)[:,:W]
        tot+=agg[ids].sum(1)
    if (tot[:,1]<=0).any():raise ValueError('bootstrap denominator')
    return np.quantile(1-tot[:,0]/tot[:,1],[.025,.975]).tolist()
def contrast(a,b,yr,t):
    return {'reduction':float(1-a.mean()/b.mean()),'ci95':bootstrap(a,b,yr,t),
        'annual':{str(v):float(1-a[yr==v].mean()/b[yr==v].mean()) for v in YEARS}}
def assess(d,r,has,te,P,D,counts):
    truth=d['Y'][te];yr=d['year'][te];t=d['start'][te]
    stats={};gg={};dd={}
    for n in NAMES:
        p=P[n];q=D[n]
        if p.shape!=(len(te),4,3) or q.shape!=(len(te),4) or not np.isfinite(p).all() or not np.isfinite(q).all() or np.any(p<0) or np.any((q<0)|(q>1)) or not np.allclose(p.sum(-1),1,atol=1e-7):raise ValueError('probabilities '+n)
        stats[n],gg[n],dd[n],pg,pd=score(p,truth,q)
    coin=np.full(pd.sum(),.25)
    primary=contrast(dd['CNN_RAW'],coin,yr[pd],t[pd])
    desc={n:contrast(dd['CNN_RAW'],dd[n],yr[pd],t[pd]) for n in NAMES if n!='CNN_RAW'}
    global_desc={n:1-float(gg['CNN_RAW'].mean()/gg[n].mean()) for n in NAMES if n!='CNN_RAW'}
    gate={'direction_reduction_ge_1pct_vs_coin':primary['reduction']>=.01,'direction_ci_lower_positive':primary['ci95'][0]>0,
        'direction_positive_4_of_5':sum(x>0 for x in primary['annual'].values())>=4,
        'direction_better_matched_last':desc['LAST_FACT']['reduction']>0,
        'global_brier_not_worse_1pct_vs_last_c1':global_desc['LAST15_C1']>=-.01}
    per_goal={}
    for n in NAMES:
        per_goal[n]={}
        for j,g in enumerate(GOALS):
            p=P[n][:,j];y=truth[:,j];q=D[n][:,j];k=y!=3;v=(y==1)|(y==2)
            per_goal[n][str(g)]={'n':int(k.sum()),'valid':int(v.sum()),'global_brier':float(((p[k]-np.eye(3)[y[k]])**2).sum(1).mean()),
                'dir_brier':float(((q[v]-(y[v]==1))**2).mean()),'dir_accuracy':float(((q[v]>=.5)==(y[v]==1)).mean())}
    image_stats={n:score(P[n][has[te]],truth[has[te]],D[n][has[te]])[0] for n in NAMES}
    return {'stage':'R17.3-C2','status':'EXPLORATORY_PASS' if all(gate.values()) else 'NO_PASS',
            'phases':len(te),'image_phases':int(has[te].sum()),'direction_phases':int(pd.sum()),
            'ambiguous_by_goal':{str(g):int((truth[:,j]==3).sum()) for j,g in enumerate(GOALS)},
            'primary_direction_vs_coin':primary,'other_direction_contrasts_descriptive':desc,'global_reduction_descriptive':global_desc,
            'gates':gate,'metrics':stats,'image_only':image_stats,'per_goal':per_goal,'train_counts':counts,
            'source_sha256':DSHA,'prior_sha256':PSHA,'holdout_accessed':False}
def evaluate(torch,d,r,has,te):
    X=d['X'];Y=d['Y'];phase=np.array([PHASES.index(v) for v in d['phase']]);n=len(te)
    P={'PHASE_C1':r['PHASE_2006'],'LAST15_C1':r['LAST15_2006'],'RAW225_C1':r['RAW225_2006']}
    D={k:directions(p) for k,p in P.items()}
    # For missing images exact C1 phase fallback; predictions for every common phase.
    for name in ['LAST_FACT','CNN_RAW']:
        P[name]=P['PHASE_C1'].copy();D[name]=D['PHASE_C1'].copy()
    counts=[]
    for v in YEARS:
        fit=(d['year']<v)&(d['end']<=year_cut(v))&has&(Y!=3).any(1)
        tr=np.flatnonzero(fit);loc=np.flatnonzero((d['year'][te]==v)&has[te]);test=te[loc]
        if len(tr)<100 or not len(test):raise ValueError('fit/test count')
        for name in ['LAST_FACT','CNN_RAW']:
            p,q,hist,params=train(torch,X,phase,Y,tr,test,name)
            P[name][loc]=p;D[name][loc]=q
            counts.append({'year':v,'model':name,'train_images':len(tr),'test_images':len(test),'parameters':params,
                           'train_loss_first':hist[0],'train_loss_last':hist[-1],
                           'known_by_goal':(Y[tr]!=3).sum(0).tolist(),
                           'valid_by_goal':((Y[tr]==1)|(Y[tr]==2)).sum(0).tolist()})
            print(v,name,'train',len(tr),'test',len(test),'params',params,'loss',round(hist[-1],6),flush=True)
    return assess(d,r,has,te,P,D,counts),P,D
class LogicTests(unittest.TestCase):
    def test_probability(self):
        p=joint(np.array([[.3,.7]]),np.array([[.8,.2]]));np.testing.assert_allclose(p.sum(-1),1)
        np.testing.assert_allclose(p[0,0],[.7,.24,.06])
        np.testing.assert_allclose(directions(p),[[.8,.2]])
    def test_train_only_scale(self):
        x=np.arange(4*225,dtype=float).reshape(4,15,15);a,b=scale(x,[0,1],[2,3]);x[2:]*=100
        np.testing.assert_array_equal(a,scale(x,[0,1],[2,3])[0]);self.assertTrue(np.isfinite(b).all())
    def test_score(self):
        Y=np.array([[1,0,2,3],[2,0,3,1]]);p=np.eye(4)[Y][:,:,:3];p[Y==3]=1/3
        q=np.where(Y==1,1.,0.);s,g,d,pg,pd=score(p,Y,q)
        self.assertEqual(s['known'],6);self.assertEqual(s['valid_direction'],4);self.assertEqual(s['phase_global_brier'],0);self.assertEqual(s['phase_direction_brier'],0)
    def test_bootstrap(self):
        yr=np.repeat(list(YEARS),12);t=np.concatenate([year_cut(v)+np.arange(12)*WEEK for v in YEARS])
        np.testing.assert_allclose(bootstrap(np.ones(60)*.9,np.ones(60),yr,t),[.1,.1])
    def test_assessment(self):
        yr=np.repeat(list(YEARS),12);n=len(yr)
        t=np.concatenate([year_cut(v)+np.arange(12)*WEEK for v in YEARS])
        y=(np.arange(n)[:,None]+np.arange(4)[None,:])%4
        d={'Y':y,'year':yr,'start':t};has=np.arange(n)%7!=0
        P={k:np.full((n,4,3),1/3) for k in NAMES};D={k:directions(P[k]) for k in NAMES}
        r=assess(d,{},has,np.arange(n),P,D,[])
        self.assertEqual(r['status'],'NO_PASS');self.assertEqual(r['direction_phases'],n)
        self.assertEqual(r['primary_direction_vs_coin']['reduction'],0.)
class TorchTests(unittest.TestCase):
    def test_loss_mask(self):
        import torch
        y=torch.tensor([[1,2,0,3],[3,0,1,2]])
        logits=torch.zeros((2,4,2),requires_grad=True)
        criterion(torch,logits,y).backward()
        self.assertEqual(float(logits.grad[0,3,0]),0.)
        self.assertEqual(float(logits.grad[0,2,1]),0.)
        self.assertTrue(torch.isfinite(logits.grad).all())
    def test_models(self):
        import torch
        rng=np.random.default_rng(31);x=rng.normal(size=(128,15,15));p=np.arange(128)%5
        y=rng.integers(0,4,size=(128,4));tr=np.arange(112);te=np.arange(112,128)
        for n in ['LAST_FACT','CNN_RAW']:
            q,d,h,k=train(torch,x,p,y,tr,te,n,epochs=2,batch=32)
            self.assertEqual(q.shape,(16,4,3));self.assertEqual(d.shape,(16,4))
            np.testing.assert_allclose(q.sum(-1),1,atol=1e-7)
            self.assertTrue(np.isfinite(h).all());self.assertTrue(k>0)
            # Same seed and CPU deterministic.
            q2,d2,_,_=train(torch,x,p,y,tr,te,n,epochs=2,batch=32);np.testing.assert_array_equal(q,q2)
    def test_small_walkforward(self):
        import torch
        rng=np.random.default_rng(18);year=np.repeat(np.arange(2016,2025),35);n=len(year)
        start=np.concatenate([year_cut(v)+np.arange(35)*24*60*60*10**9 for v in range(2016,2025)])
        x=rng.normal(size=(n,15,15));y=(np.arange(n)[:,None]+np.arange(4)[None,:])%4
        has=np.arange(n)%17!=0;x[~has]=np.nan
        d={'X':x,'Y':y,'year':year,'start':start,'end':start+60*10**9,'phase':np.array(PHASES)[np.arange(n)%5]}
        te=np.flatnonzero(year>=2020);base=np.full((len(te),4,3),1/3)
        r={k:base.copy() for k in ['PHASE_2006','LAST15_2006','RAW225_2006']}
        res,P,D=evaluate(torch,d,r,has,te)
        self.assertEqual(res['phases'],175)
        np.testing.assert_array_equal(P['CNN_RAW'][~has[te]],base[~has[te]])
def main():
    p=argparse.ArgumentParser();p.add_argument('--logic-test',action='store_true');p.add_argument('--self-test',action='store_true')
    p.add_argument('--input',type=Path);p.add_argument('--prior',type=Path);p.add_argument('--out',type=Path);p.add_argument('--execute',action='store_true');a=p.parse_args()
    if a.logic_test or a.self_test:
        if a.self_test:configure_torch()
        s=unittest.defaultTestLoader.loadTestsFromTestCase(LogicTests)
        if a.self_test:s.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(TorchTests))
        if not unittest.TextTestRunner(verbosity=2).run(s).wasSuccessful():raise SystemExit(1)
        return
    if not a.execute or not all((a.input,a.prior,a.out)) or a.out.exists():p.error('explicit --execute, input, prior and new out required')
    torch=configure_torch();d,r,has,te=load(a.input,a.prior)
    result,P,D=evaluate(torch,d,r,has,te)
    a.out.mkdir(parents=True)
    f=a.out/'predicciones_CNN_OOF.npz'
    np.savez_compressed(f,start=d['start'][te],end=d['end'][te],year=d['year'][te],phase=d['phase'][te],
        image=has[te],Y=d['Y'][te],goals=d['goals'],labels=d['labels'],**P,**{k+'_p_up_given_valid':v for k,v in D.items()})
    result['prediction_sha256']=sha(f);result['script_sha256']=sha(Path(__file__))
    result['versions']={'numpy':np.__version__,'torch':torch.__version__}
    (a.out/'informe_R17_3_C2.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ['stage','status','phases','image_phases','direction_phases','gates','primary_direction_vs_coin','other_direction_contrasts_descriptive','global_reduction_descriptive','metrics','per_goal','prediction_sha256']},indent=2),flush=True)
    print('Informe:',a.out/'informe_R17_3_C2.json',flush=True)
if __name__=='__main__':main()
