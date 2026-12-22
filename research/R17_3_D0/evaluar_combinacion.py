"""R17.3-D0: frozen C122 amplitude gate plus frozen GAF direction; NO fitting."""
import argparse,csv,gzip,json,unittest
from pathlib import Path
import numpy as np
import entrenar_R17_3_C2 as base
BASE_SHA='46c453d38e2026d4ba3e176306ffee1693adb515c8739481c49627b0b2a6b38e'
C122_SHA='afdd0ba68cd5ae25b25b2d52278f658c5065a1dc3360af4cc09c6210f20b32f2'
GAF_SHA='c03327db17e5097e0c50c3918d4c1703e4947e941f22d966a808cfd4cf1d4423'
MODELS=['PHASE_C1','LAST_FACT','CNN_GAF'];Q=np.array([.1,.25,.5,.75,.9])
C_NAMES=['C122_2016','C122_2006','C122_RAW_archived']
EXPECTED=[3.525373647470191,3.48682551224936,3.5382431122217812]
def check_base():
    if base.sha(Path(base.__file__))!=BASE_SHA:raise ValueError('base script SHA')
def load(dataset,forecasts,gaf):
    d=base.read_npz(dataset,C122_SHA);r=base.read_npz(gaf,GAF_SHA)
    n=len(r['start'])
    if n!=6449 or r['Y'].shape!=(n,4) or r['goals'].tolist()!=base.GOALS or r['labels'].tolist()!=['NONE','UP','DOWN','AMBIGUOUS'] or not np.isin(r['Y'],[0,1,2,3]).all():raise ValueError('GAF schema')
    if not np.all((r['year']>=2020)&(r['year']<=2024)) or np.any(np.diff(r['start'])<=0) or r['image'].sum()!=6169:raise ValueError('GAF cohort')
    keys=list(zip(map(int,r['start']),map(int,r['end'])))
    ix={k:i for i,k in enumerate(keys)}
    if len(ix)!=n:raise ValueError('keys')
    di={(int(s),int(e)):i for i,(s,e) in enumerate(zip(d['start'],d['end']))}
    sel=np.array([di[k] for k in keys])
    if not np.array_equal(d['year'][sel],r['year']) or not np.array_equal(d['phase'][sel],r['phase']):raise ValueError('dataset join')
    y=d['R'][sel];q={m:np.full((n,5),np.nan) for m in C_NAMES}
    with gzip.open(forecasts,'rt',newline='') as f:
        rd=csv.DictReader(f)
        if not set(['start','end','year','model','P10','P25','P50','P75','P90'])<=set(rd.fieldnames or []):raise ValueError('CSV schema')
        for row in rd:
            m=row['model'];k=(int(row['start']),int(row['end']))
            if m not in q or k not in ix:raise ValueError('unexpected prediction')
            i=ix[k]
            if int(row['year'])!=int(r['year'][i]) or np.isfinite(q[m][i]).any():raise ValueError('duplicate/year')
            v=np.array([float(row[x]) for x in ['P10','P25','P50','P75','P90']])
            if not np.isfinite(v).all() or np.any(v<0) or np.any(np.diff(v)<0):raise ValueError('quantiles')
            q[m][i]=v
    for m,expected in zip(C_NAMES,EXPECTED):
        z=q[m]
        if not np.isfinite(z).all():raise ValueError('incomplete '+m)
        err=y[:,None]-z;score=np.maximum(Q*err,(Q-1)*err).mean()
        if not np.isclose(score,expected,rtol=0,atol=1e-9):raise ValueError(f'pinball mismatch {m} {score}')
    for m in MODELS:
        p=r[m];z=r[m+'_p_up_given_valid']
        if p.shape!=(n,4,3) or z.shape!=(n,4) or not np.isfinite(p).all() or not np.isfinite(z).all() or (p<0).any() or ((z<0)|(z>1)).any() or not np.allclose(p.sum(-1),1,atol=1e-7):raise ValueError('prediction '+m)
    return r,q['C122_2006']
def gate(q50,goals):
    # Fixed rule before inspecting selected outcomes: predicted phase range median >= target.
    return q50[:,None]>=np.asarray(goals)[None,:]
def rates(mask,Y):
    known=Y!=3;valid=(Y==1)|(Y==2);n=int((mask&known).sum());v=int((mask&valid).sum())
    return dict(selected=int(mask.sum()),known=n,valid=v,up=int((mask&(Y==1)).sum()),down=int((mask&(Y==2)).sum()),ambiguous=int((mask&~known).sum()),valid_rate=v/n if n else None)
def loss_by_phase(D,Y,mask):
    use=mask&((Y==1)|(Y==2));ok=use.any(1)
    z=(D-(Y==1))**2
    return (z*use).sum(1)[ok]/use.sum(1)[ok],ok,use
def evaluate(r,Q):
    Y=r['Y'];S=gate(Q[:,2],r['goals']);n=len(Y);K=np.ones_like(S,bool)
    selected={str(g):{'all':rates(K[:,j],Y[:,j]),'gated':rates(S[:,j],Y[:,j]),'rejected':rates(~S[:,j],Y[:,j]),
                      'gated_image':rates(S[:,j]&r['image'],Y[:,j])} for j,g in enumerate(r['goals'])}
    d={m:r[m+'_p_up_given_valid'] for m in MODELS}
    scores={};losses={}
    for m,D in d.items():
        a,ok,use=loss_by_phase(D,Y,S);losses[m]=a
        scores[m]={'direction_brier_phase':float(a.mean()) if len(a) else None,
                   'direction_accuracy':float(((D[use]>=.5)==(Y[use]==1)).mean()) if use.any() else None,
                   'known_valid_rows':int(use.sum())}
    a=losses['CNN_GAF'];yr=r['year'][ok];t=r['start'][ok]
    annual={str(v):int((yr==v).sum()) for v in base.YEARS}
    power=min(annual.values())>=100
    primary=base.contrast(a,np.full(len(a),.25),yr,t) if power else None
    matched=base.contrast(a,losses['LAST_FACT'],yr,t) if power else None
    phase_ref=base.contrast(a,losses['PHASE_C1'],yr,t) if power else None
    # Descriptive, not a strategy: predict most likely direction on every selected determinate row.
    choose=d['CNN_GAF']>=.5;known=Y!=3;valid=(Y==1)|(Y==2)
    hit=S&known&valid&(choose==(Y==1));known_sel=S&known
    hit_by_goal={str(g):dict(hits=int(hit[:,j].sum()),known_selected=int(known_sel[:,j].sum()),
         hit_rate=float(hit[:,j].sum()/known_sel[:,j].sum()) if known_sel[:,j].any() else None) for j,g in enumerate(r['goals'])}
    gates={'enough_valid_phases_each_year':power,
           'direction_reduction_ge_1pct':bool(power and primary['reduction']>=.01),
           'direction_ci_lower_positive':bool(power and primary['ci95'][0]>0),
           'favorable_4_of_5':bool(power and sum(v>0 for v in primary['annual'].values())>=4),
           'direction_better_last_fact':bool(power and matched['reduction']>0),
           'direction_better_phase_prior':bool(power and phase_ref['reduction']>0)}
    status='EXPLORATORY_PASS' if all(gates.values()) else 'NO_PASS' if power else 'INCONCLUSIVE_COVERAGE'
    return dict(stage='R17.3-D0',status=status,phases=n,selected_phase_goal=int(S.sum()),
          selected_phases=int(S.any(1).sum()),selected_valid_direction_phases=int(ok.sum()),valid_phases_by_year=annual,
          gates=gates,primary_direction_vs_coin=primary,matched_last_direction=matched,phase_direction=phase_ref,
          scores=scores,selection_by_goal=selected,chosen_side_hit_by_goal=hit_by_goal,holdout_accessed=False)
class Tests(unittest.TestCase):
    def test_gate(self):
        np.testing.assert_array_equal(gate(np.array([10,25]),[10,20,30,40]),[[True,False,False,False],[True,True,False,False]])
    def test_masks(self):
        Y=np.array([[1,2,0,3],[0,3,1,2]]);s=np.array([[1,1,1,1],[1,0,0,0]],bool)
        a,ok,m=loss_by_phase(np.full(Y.shape,.5),Y,s);np.testing.assert_allclose(a,[.25]);np.testing.assert_array_equal(ok,[True,False])
        self.assertEqual(rates(s,Y)['known'],4);self.assertEqual(rates(s,Y)['valid'],2)
    def test_full(self):
        yr=np.repeat(list(base.YEARS),120);n=len(yr);t=np.concatenate([base.year_cut(v)+np.arange(120)*24*60*60*10**9 for v in base.YEARS])
        y=(np.arange(n)[:,None]+np.arange(4)[None,:])%4
        r={'year':yr,'start':t,'Y':y,'image':np.ones(n,bool),'goals':np.array(base.GOALS)}
        for m in MODELS:r[m+'_p_up_given_valid']=np.full((n,4),.5)
        q=np.tile([10,20,40,50,60],(n,1));z=evaluate(r,q)
        self.assertEqual(z['status'],'NO_PASS');self.assertEqual(z['primary_direction_vs_coin']['reduction'],0.)
        self.assertEqual(z['selected_phase_goal'],4*n)
def main():
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--execute',action='store_true')
    for k in ['dataset','forecasts','gaf','out']:p.add_argument('--'+k,type=Path)
    a=p.parse_args();check_base()
    if a.self_test:
        unittest.main(argv=['evaluar_combinacion.py'],verbosity=2);return
    if not a.execute or not all((a.dataset,a.forecasts,a.gaf,a.out)) or a.out.exists():p.error('explicit --execute, files, new out')
    r,q=load(a.dataset,a.forecasts,a.gaf);z=evaluate(r,q)
    z.update(dataset_sha256=C122_SHA,gaf_sha256=GAF_SHA,forecast_sha256=base.sha(a.forecasts),script_sha256=base.sha(Path(__file__)))
    a.out.mkdir(parents=True);(a.out/'informe_R17_3_D0.json').write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
    print(json.dumps(z,indent=2,allow_nan=False));print('Informe:',a.out/'informe_R17_3_D0.json')
if __name__=='__main__':main()
