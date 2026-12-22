"""R17.3-B0E: preopening RAW15 and objective first-hit labels; no model fitting."""
import argparse, hashlib, json, unittest
from pathlib import Path
import numpy as np
import ampliar_C122 as c122
import raw15
M=c122.M
GOALS=np.array([10,20,30,40],dtype=np.int64)
LABELS=['NONE','UP','DOWN','AMBIGUOUS']
DATA_SHA='afdd0ba68cd5ae25b25b2d52278f658c5065a1dc3360af4cc09c6210f20b32f2'
C122_SHA='7209d005a55703de0be3f56d1d424bfadb0463f3c97102e35f3bcda4ad36314d'
RAW_SHA='316844b4dd724908927a375d7e2f731263c30aec26d133f632e9c43018bc325b'
def load(p):
    with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
def side(x,goal):
    """Bounds on excursion against the direction up to and including first hit.
    x: signed OHLC ticks relative to phase opening; OHLC order within bar unknown.
    """
    target=int(goal)*10;adverse=int(goal)*2
    hits=np.flatnonzero(x.max(axis=1)>=target)
    if not len(hits):return False,False
    i=int(hits[0])
    lower=max(0,int(-x[:i].min(initial=0)),int(-x[i,0]))
    upper=lower if x[i,0]>=target else max(lower,int(-x[i].min()))
    return upper<=adverse,lower<=adverse
def label(b,goal):
    x=b-b[0,0]
    us,up=side(x,goal);ds,dp=side(-x,goal)
    if us and ds:raise ValueError('both directions secure')
    if us and not dp:return 1
    if ds and not up:return 2
    if not up and not dp:return 0
    return 3
def extract(t,b,d,r):
    end,bar=raw15.aggregate(t,b);F=raw15.features(end,bar)
    n=len(d['start']);X=np.full((n,15,15),np.nan,dtype=np.float32)
    Y=np.full((n,len(GOALS)),-1,dtype=np.int8)
    archive=np.zeros(n,dtype=bool);arcidx={(int(s),int(e)):i for i,(s,e) in enumerate(zip(r['start'],r['end']))}
    for i,(s,e) in enumerate(zip(d['start'],d['end'])):
        s,e=int(s),int(e);j,k=np.searchsorted(t,[s,e]);duration=(e-s)//M
        if k-j!=duration or duration!=d['duration'][i] or not np.array_equal(t[j:k],s+np.arange(duration)*M):raise ValueError('phase continuity')
        a=b[j:k]
        if not np.isclose((a[:,1].max()-a[:,2].min())/10,d['R'][i],rtol=0,atol=1e-9):raise ValueError('range differs')
        q=arcidx.get((s,e))
        if q is not None:
            h=hashlib.sha256(np.asarray(a,dtype='<i8',order='C').tobytes()).hexdigest().encode()
            if h!=r['phase_sha'][q] or d['year'][i]!=r['year'][q] or d['phase'][i]!=r['phase'][q]:raise ValueError('archived phase differs')
            archive[i]=True
        for g,goal in enumerate(GOALS):Y[i,g]=label(a,goal)
        w=raw15.window(end,F,s)
        if w is not None:X[i]=w
    if archive.sum()!=len(r['start']) or np.any(Y<0):raise ValueError('archive reconciliation')
    return X,Y,archive,len(end)
def summary(d,X,Y,archive):
    complete=np.isfinite(X).all(axis=(1,2))
    if np.any(np.isfinite(X).any(axis=(1,2))!=complete):raise ValueError('partial image')
    def tally(m):
        n=int(m.sum());a=m&complete
        return {'phases':n,'images':int(a.sum()),'coverage':float(a.sum()/n) if n else None,
                'labels_all':{str(g):{s:int((m&(Y[:,j]==k)).sum()) for k,s in enumerate(LABELS)} for j,g in enumerate(GOALS)},
                'labels_with_image':{str(g):{s:int((a&(Y[:,j]==k)).sum()) for k,s in enumerate(LABELS)} for j,g in enumerate(GOALS)}}
    return {'overall':tally(np.ones(len(X),bool)), 'archived_2020_24':tally(archive&(d['year']>=2020)),
            'by_year':{str(y):tally(d['year']==y) for y in np.unique(d['year'])},
            'by_phase':{str(p):tally(d['phase']==p) for p in np.unique(d['phase'])},
            'by_period':{k:tally(m) for k,m in [('2006_2015',d['year']<2016),('2016_2019',(d['year']>=2016)&(d['year']<=2019)),('2020_2024_archived',archive&(d['year']>=2020))]}}
class Tests(unittest.TestCase):
    def test_up_down(self):
        b=np.array([[1000,1100,980,1090],[1090,1100,800,900]])
        self.assertEqual(label(b,10),1);self.assertEqual(label(-b,10),2)
    def test_ambiguous_first_bar(self):
        self.assertEqual(label(np.array([[1000,1100,979,1050]]),10),3)
        self.assertEqual(label(np.array([[1000,1110,890,1000]]),10),3)
    def test_adverse_before_hit(self):
        self.assertEqual(label(np.array([[1000,1010,979,1005],[1005,1100,1000,1090]]),10),0)
    def test_open_hit(self):
        self.assertEqual(label(np.array([[1000,1010,990,1000],[1100,1110,975,990]]),10),1)
    def test_no_hit(self):
        self.assertEqual(label(np.array([[1000,1050,950,1000]]),10),0)
    def test_boundary(self):
        self.assertEqual(label(np.array([[1000,1100,980,1000]]),10),1)
    def test_causal_image(self):
        end=np.arange(1,31)*15*M;F=np.arange(450).reshape(30,15)
        self.assertTrue(np.array_equal(raw15.window(end,F,30*15*M),F[14:29]))
        self.assertIsNone(raw15.window(np.delete(end,25),np.delete(F,25,0),30*15*M))
def cli():
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--panel',type=Path);p.add_argument('--prepared',type=Path);p.add_argument('--geom-reference',type=Path);p.add_argument('--out',type=Path);p.add_argument('--inventory',action='store_true');a=p.parse_args()
    if a.self_test:
        unittest.main(argv=['inventario.py'],verbosity=2);return
    if not a.inventory or not all((a.panel,a.prepared,a.geom_reference,a.out)) or a.out.exists():p.error('require --inventory, paths, new output directory')
    c122.expect(Path(c122.__file__),C122_SHA);c122.expect(Path(raw15.__file__),RAW_SHA)
    c122.expect(a.prepared/'C122_dataset.npz',DATA_SHA);c122.expect(a.geom_reference,raw15.R_SHA)
    d=load(a.prepared/'C122_dataset.npz');r=load(a.geom_reference)
    if len(d['year'])!=24262 or len(r['year'])!=11237 or not np.all((d['year']>=2006)&(d['year']<=2024)):raise ValueError('cohort')
    t,b=c122.panel(a.panel)
    X,Y,archive,nb=extract(t,b,d,r)
    result={'stage':'R17.3-B0E','status':'INVENTORY_COMPLETE_NO_TRAINING','shape':list(X.shape),'m15_complete':nb,
            'features':raw15.FEATURES,'goals_pips':GOALS.tolist(),'adverse_fraction':.2,'labels':LABELS,
            'archive_parity':int(archive.sum()),'source_C122_sha256':DATA_SHA,'geom_sha256':raw15.R_SHA,
            'script_sha256':c122.sha(Path(__file__)),'holdout_accessed':False,**summary(d,X,Y,archive)}
    a.out.mkdir(parents=True)
    np.savez_compressed(a.out/'imagenes_RAW15_preapertura.npz',X=X,Y=Y,start=d['start'],end=d['end'],phase=d['phase'],year=d['year'],duration=d['duration'],R=d['R'],atr=d['atr'],archived=archive,goals=GOALS,labels=np.array(LABELS),features=np.array(raw15.FEATURES))
    result['output_sha256']=c122.sha(a.out/'imagenes_RAW15_preapertura.npz')
    (a.out/'informe_R17_3_B0E.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ['stage','status','shape','archive_parity','overall','by_period','output_sha256']},indent=2),flush=True)
    print('Informe:',a.out/'informe_R17_3_B0E.json')
if __name__=='__main__':cli()
