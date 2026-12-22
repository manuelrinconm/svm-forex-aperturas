"""R17.3-C3: signed Gramian Angular Fields + compact spatial CNN, same walk-forward."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='2'
import argparse,json,unittest
from pathlib import Path
import numpy as np
import entrenar_R17_3_C2 as base
BASE_SHA='46c453d38e2026d4ba3e176306ffee1693adb515c8739481c49627b0b2a6b38e'
PRIOR_SHA='c637ad3d3c09a7d1d01c5c10ae0ae7f8f6d181f0760b77f01f71cdbbfeead999'
OLD=base.NAMES;NEW='CNN_GAF'
def integrity():
    if base.sha(Path(base.__file__))!=BASE_SHA:raise ValueError('C2 script SHA mismatch')
def load(data,prior):
    d=base.read_npz(data,base.DSHA);r=base.read_npz(prior,PRIOR_SHA)
    if d['X'].shape!=(24262,15,15) or d['Y'].shape!=(24262,4) or d['goals'].tolist()!=base.GOALS or not np.isin(d['Y'],[0,1,2,3]).all():raise ValueError('schema')
    if np.any(np.diff(d['start'])<=0) or np.any(d['end']<=d['start']) or np.any(d['end'][:-1]>d['start'][1:]):raise ValueError('clock')
    yr=d['start'].astype('datetime64[ns]').astype('datetime64[Y]').astype(int)+1970
    if not np.array_equal(yr,d['year']) or not np.all((yr>=2006)&(yr<=2024)) or d['archived'].sum()!=11237:raise ValueError('cohort')
    has=np.isfinite(d['X']).all((1,2));te=np.flatnonzero(d['archived']&(yr>=2020))
    if has.sum()!=23253 or len(te)!=6449 or has[te].sum()!=6169 or (np.isfinite(d['X']).any((1,2))!=has).any():raise ValueError('mask')
    for k in ['start','end','year','phase','Y']:
        if not np.array_equal(d[k][te],r[k]):raise ValueError('prior join '+k)
    if not np.array_equal(has[te],r['image']) or not np.array_equal(d['goals'],r['goals']) or not np.array_equal(d['labels'],r['labels']):raise ValueError('prior schema')
    for name in OLD:
        v=r[name];q=r[name+'_p_up_given_valid']
        if v.shape!=(len(te),4,3) or q.shape!=(len(te),4) or not np.isfinite(v).all() or not np.isfinite(q).all() or np.any(v<0) or np.any((q<0)|(q>1)) or not np.allclose(v.sum(-1),1,atol=1e-7):raise ValueError('prior probabilities '+name)
    return d,r,has,te
def gaf_np(x):
    # x is training-standardized price features, batch,time,feature.
    z=np.tanh(x.transpose(0,2,1)/2);s=np.sqrt(np.maximum(0,1-z*z))
    g=z[:,:,:,None]*z[:,:,None,:]-s[:,:,:,None]*s[:,:,None,:]
    d=s[:,:,:,None]*z[:,:,None,:]-z[:,:,:,None]*s[:,:,None,:]
    return np.concatenate([g,d],axis=1)
def gaf_torch(torch,x):
    z=torch.tanh(x.transpose(1,2)/2)
    s=torch.sqrt((1-z*z).clamp_min(0.))
    g=z.unsqueeze(-1)*z.unsqueeze(-2)-s.unsqueeze(-1)*s.unsqueeze(-2)
    d=s.unsqueeze(-1)*z.unsqueeze(-2)-z.unsqueeze(-1)*s.unsqueeze(-2)
    return torch.cat((g,d),dim=1)
def model(torch):
    nn=torch.nn
    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.conv=nn.Sequential(nn.Conv2d(30,8,1),nn.ReLU(),
                nn.Conv2d(8,8,3,padding=1),nn.ReLU(),nn.AdaptiveAvgPool2d((3,3)))
            self.head=nn.Sequential(nn.Linear(72+15+5,32),nn.ReLU(),nn.Linear(32,8))
        def forward(self,x,phase):
            img=gaf_torch(torch,x);v=self.conv(img).reshape(len(x),72)
            return self.head(torch.cat((v,x[:,-1,:],phase),dim=1)).reshape(-1,4,2)
    return Net()
def train(torch,X,ph,Y,tr,te,epochs=base.EPOCHS,batch=base.BATCH):
    a,b=base.scale(X,tr,te);torch.manual_seed(base.SEED);net=model(torch).cpu()
    opt=torch.optim.AdamW(net.parameters(),lr=.001,weight_decay=.01)
    ax=torch.from_numpy(a);bx=torch.from_numpy(b);ap=torch.from_numpy(np.eye(5,dtype=np.float32)[ph[tr]])
    bp=torch.from_numpy(np.eye(5,dtype=np.float32)[ph[te]]);y=torch.from_numpy(Y[tr].astype(np.int64))
    gen=torch.Generator(device='cpu');gen.manual_seed(base.SEED);hist=[]
    for epoch in range(epochs):
        net.train();order=torch.randperm(len(tr),generator=gen);total=0.
        for i in range(0,len(tr),batch):
            ix=order[i:i+batch];opt.zero_grad(set_to_none=True)
            loss=base.criterion(torch,net(ax[ix],ap[ix]),y[ix])
            if not torch.isfinite(loss):raise ValueError('loss')
            loss.backward();torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
            opt.step();total+=float(loss.detach())*len(ix)
        hist.append(total/len(tr))
        if epochs==base.EPOCHS and (epoch+1)%5==0:print('  GAF epoch',epoch+1,'/',epochs,'loss',round(hist[-1],6),flush=True)
    probs=[];dirs=[];net.eval()
    with torch.no_grad():
        for i in range(0,len(te),batch):
            q=torch.sigmoid(net(bx[i:i+batch],bp[i:i+batch])).double().numpy()
            probs.append(base.joint(q[:,:,0],q[:,:,1]));dirs.append(q[:,:,1])
    return np.concatenate(probs),np.concatenate(dirs),hist,sum(p.numel() for p in net.parameters())
def assess(d,has,te,P,D,counts):
    y=d['Y'][te];yr=d['year'][te];t=d['start'][te];metrics={};gg={};dd={}
    for n in OLD+[NEW]:
        p=P[n];q=D[n]
        if p.shape!=(len(te),4,3) or q.shape!=(len(te),4) or not np.isfinite(p).all() or not np.isfinite(q).all() or (p<0).any() or ((q<0)|(q>1)).any() or not np.allclose(p.sum(-1),1,atol=1e-7):raise ValueError('probabilities '+n)
        metrics[n],gg[n],dd[n],pg,pd=base.score(p,y,q)
    primary=base.contrast(dd[NEW],np.full(pd.sum(),.25),yr[pd],t[pd])
    desc={n:base.contrast(dd[NEW],dd[n],yr[pd],t[pd]) for n in OLD}
    glob={n:1-float(gg[NEW].mean()/gg[n].mean()) for n in OLD}
    gates=dict(direction_reduction_ge_1pct_vs_coin=primary['reduction']>=.01,direction_ci_lower_positive=primary['ci95'][0]>0,
        direction_positive_4_of_5=sum(v>0 for v in primary['annual'].values())>=4,
        direction_better_raw_and_last=desc['CNN_RAW']['reduction']>0 and desc['LAST_FACT']['reduction']>0,
        global_brier_not_worse_1pct_vs_last_c1=glob['LAST15_C1']>=-.01)
    per={}
    for n in OLD+[NEW]:
        per[n]={}
        for j,g in enumerate(base.GOALS):
            yy=y[:,j];p=P[n][:,j];q=D[n][:,j];k=yy!=3;v=(yy==1)|(yy==2)
            per[n][str(g)]={'n':int(k.sum()),'valid':int(v.sum()),'global_brier':float(((p[k]-np.eye(3)[yy[k]])**2).sum(1).mean()),
             'dir_brier':float(((q[v]-(yy[v]==1))**2).mean()),'dir_accuracy':float(((q[v]>=.5)==(yy[v]==1)).mean())}
    return dict(stage='R17.3-C3',status='EXPLORATORY_PASS' if all(gates.values()) else 'NO_PASS',phases=len(te),image_phases=int(has[te].sum()),direction_phases=int(pd.sum()),
        gates=gates,primary_direction_vs_coin=primary,other_direction_contrasts_descriptive=desc,global_reduction_descriptive=glob,metrics=metrics,per_goal=per,
        image_only={n:base.score(P[n][has[te]],y[has[te]],D[n][has[te]])[0] for n in OLD+[NEW]},train_counts=counts,
        ambiguous_by_goal={str(g):int((y[:,j]==3).sum()) for j,g in enumerate(base.GOALS)},source_sha256=base.DSHA,prior_sha256=PRIOR_SHA,holdout_accessed=False)
def evaluate(torch,d,r,has,te,epochs=base.EPOCHS):
    X=d['X'];Y=d['Y'];ph=np.array([base.PHASES.index(v) for v in d['phase']])
    P={n:r[n] for n in OLD};D={n:r[n+'_p_up_given_valid'] for n in OLD}
    P[NEW]=P['PHASE_C1'].copy();D[NEW]=D['PHASE_C1'].copy();counts=[]
    for v in base.YEARS:
        tr=np.flatnonzero((d['year']<v)&(d['end']<=base.year_cut(v))&has&(Y!=3).any(1))
        loc=np.flatnonzero((d['year'][te]==v)&has[te]);ti=te[loc]
        if len(tr)<100 or not len(ti):raise ValueError('cohort')
        print(v,'CNN_GAF train',len(tr),'test',len(ti),flush=True)
        p,q,h,k=train(torch,X,ph,Y,tr,ti,epochs=epochs)
        P[NEW][loc]=p;D[NEW][loc]=q
        counts.append(dict(year=v,train_images=len(tr),test_images=len(ti),parameters=k,loss_first=h[0],loss_last=h[-1],
            known_by_goal=(Y[tr]!=3).sum(0).tolist(),valid_by_goal=((Y[tr]==1)|(Y[tr]==2)).sum(0).tolist()))
    return assess(d,has,te,P,D,counts),P,D
class Logic(unittest.TestCase):
    def test_gaf_structure(self):
        x=np.random.default_rng(1).normal(size=(3,15,15));g=gaf_np(x);self.assertEqual(g.shape,(3,30,15,15))
        np.testing.assert_allclose(g[:,:15],g[:,:15].transpose(0,1,3,2))
        np.testing.assert_allclose(g[:,15:],-g[:,15:].transpose(0,1,3,2))
        np.testing.assert_allclose(np.diagonal(g[:,15:],axis1=2,axis2=3),0)
        z=np.tanh(x.transpose(0,2,1)/2);np.testing.assert_allclose(np.diagonal(g[:,:15],axis1=2,axis2=3),2*z*z-1)
    def test_sign(self):
        x=np.random.default_rng(2).normal(size=(2,15,15));a=gaf_np(x);b=gaf_np(-x)
        np.testing.assert_allclose(a[:,:15],b[:,:15]);np.testing.assert_allclose(a[:,15:],-b[:,15:])
    def test_assessment(self):
        yr=np.repeat(list(base.YEARS),12);n=len(yr);t=np.concatenate([base.year_cut(v)+np.arange(12)*base.WEEK for v in base.YEARS])
        y=(np.arange(n)[:,None]+np.arange(4)[None,:])%4
        d={'year':yr,'start':t,'Y':y};has=np.arange(n)%7!=0
        P={k:np.full((n,4,3),1/3) for k in OLD+[NEW]};D={k:base.directions(P[k]) for k in P}
        r=assess(d,has,np.arange(n),P,D,[]);self.assertEqual(r['status'],'NO_PASS');self.assertEqual(r['primary_direction_vs_coin']['reduction'],0.)
class Torch(unittest.TestCase):
    def test_exact_encoding(self):
        import torch
        x=np.random.default_rng(4).normal(size=(4,15,15)).astype(np.float32)
        np.testing.assert_allclose(gaf_torch(torch,torch.from_numpy(x)).numpy(),gaf_np(x),atol=1e-6)
    def test_fit(self):
        import torch
        rng=np.random.default_rng(8);x=rng.normal(size=(120,15,15));ph=np.arange(120)%5;y=rng.integers(0,4,size=(120,4))
        tr=np.arange(100);te=np.arange(100,120)
        a,b,h,k=train(torch,x,ph,y,tr,te,epochs=2,batch=32);self.assertEqual(a.shape,(20,4,3));self.assertEqual(b.shape,(20,4))
        np.testing.assert_allclose(a.sum(-1),1,atol=1e-7);self.assertTrue(np.isfinite(h).all())
        a2,b2,_,_=train(torch,x,ph,y,tr,te,epochs=2,batch=32);np.testing.assert_array_equal(a,a2)
    def test_small_walkforward(self):
        import torch
        rng=np.random.default_rng(11);yr=np.repeat(np.arange(2016,2025),35);n=len(yr)
        t=np.concatenate([base.year_cut(v)+np.arange(35)*24*60*60*10**9 for v in range(2016,2025)])
        x=rng.normal(size=(n,15,15));y=(np.arange(n)[:,None]+np.arange(4)[None,:])%4
        has=np.arange(n)%17!=0;x[~has]=np.nan
        d={'X':x,'Y':y,'year':yr,'start':t,'end':t+60*10**9,'phase':np.array(base.PHASES)[np.arange(n)%5]}
        te=np.flatnonzero(yr>=2020);p=np.full((len(te),4,3),1/3)
        r={k:p.copy() for k in OLD}
        r.update({k+'_p_up_given_valid':base.directions(p) for k in OLD})
        result,P,D=evaluate(torch,d,r,has,te,epochs=2)
        self.assertEqual(result['phases'],175)
        np.testing.assert_array_equal(P[NEW][~has[te]],p[~has[te]])
def main():
    p=argparse.ArgumentParser();p.add_argument('--logic-test',action='store_true');p.add_argument('--self-test',action='store_true');p.add_argument('--execute',action='store_true')
    p.add_argument('--input',type=Path);p.add_argument('--prior',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    integrity()
    if a.logic_test or a.self_test:
        s=unittest.defaultTestLoader.loadTestsFromTestCase(Logic)
        if a.self_test:
            base.configure_torch();s.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(Torch))
        if not unittest.TextTestRunner(verbosity=2).run(s).wasSuccessful():raise SystemExit(1)
        return
    if not a.execute or not all((a.input,a.prior,a.out)) or a.out.exists():p.error('explicit --execute, paths, new output')
    torch=base.configure_torch();d,r,has,te=load(a.input,a.prior);result,P,D=evaluate(torch,d,r,has,te)
    a.out.mkdir(parents=True);f=a.out/'predicciones_GAF_OOF.npz'
    np.savez_compressed(f,start=d['start'][te],end=d['end'][te],year=d['year'][te],phase=d['phase'][te],image=has[te],Y=d['Y'][te],goals=d['goals'],labels=d['labels'],**P,**{k+'_p_up_given_valid':v for k,v in D.items()})
    result.update(prediction_sha256=base.sha(f),script_sha256=base.sha(Path(__file__)),versions=dict(numpy=np.__version__,torch=torch.__version__))
    (a.out/'informe_R17_3_C3.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ['stage','status','phases','image_phases','direction_phases','gates','primary_direction_vs_coin','other_direction_contrasts_descriptive','global_reduction_descriptive','metrics','per_goal','prediction_sha256']},indent=2),flush=True)
    print('Informe:',a.out/'informe_R17_3_C3.json',flush=True)
if __name__=='__main__':main()
