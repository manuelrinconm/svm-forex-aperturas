"""R17.3-C4A: sequence availability, exact RAW15 parity; no fit."""
import argparse,json,unittest
from pathlib import Path
import numpy as np
import ampliar_C122 as c122
import raw15
DSHA='e134a158574892f4639e669bcafcb630b1d234c9baa457f781521bdab5361782'
CSHA='7209d005a55703de0be3f56d1d424bfadb0463f3c97102e35f3bcda4ad36314d'
RSHA='316844b4dd724908927a375d7e2f731263c30aec26d133f632e9c43018bc325b'
LENGTHS=[1,5,10,15]
def integrity():
    c122.expect(Path(c122.__file__),CSHA);c122.expect(Path(raw15.__file__),RSHA)
def read(p):
    c122.expect(p,DSHA)
    with np.load(p,allow_pickle=False) as f:d={k:f[k] for k in f.files}
    if d['X'].shape!=(24262,15,15) or d['Y'].shape!=(24262,4) or not np.isin(d['Y'],[0,1,2,3]).all():raise ValueError('schema')
    if not np.all((d['year']>=2006)&(d['year']<=2024)) or d['archived'].sum()!=11237:raise ValueError('cohort')
    return d
def seq(end,F,s):
    """Right-aligned 29x15 features compactly encode up to 15 overlapping RAW15 windows."""
    a=np.full((29,15),np.nan,dtype=np.float32);n=0
    for k in range(15):
        w=raw15.window(end,F,int(s)-k*15*raw15.M)
        if w is None:break
        w=w.astype(np.float32)
        if k==0:a[14:]=w
        else:
            # New earlier first row, 14 overlapping rows must be identical.
            if not np.array_equal(w[1:],a[15-k:29-k]):raise ValueError('overlap')
            a[14-k]=w[0]
        n+=1
    return a,n
def extract(t,b,d):
    end,bar=raw15.aggregate(t,b);F=raw15.features(end,bar)
    n=len(d['start']);S=np.full((n,29,15),np.nan,dtype=np.float32);C=np.zeros(n,np.int8)
    for i,s in enumerate(d['start']):
        a,k=seq(end,F,int(s));S[i]=a;C[i]=k
        if not np.array_equal(a[-15:],d['X'][i],equal_nan=True):raise ValueError(f'RAW15 parity row {i}')
    for k in LENGTHS:
        if not np.array_equal(C>=k,np.isfinite(S[:,-(14+k):]).all((1,2))):raise ValueError('coverage mismatch')
    return S,C,len(end)
def summary(d,C):
    Y=d['Y']
    def stat(m):
        total=int(m.sum());out={'phases':total}
        for k in LENGTHS:
            a=m&(C>=k);n=int(a.sum())
            out[str(k)]={'n':n,'coverage':n/total if total else None,
                'labels':{str(g):{str(l):int((a&(Y[:,j]==i)).sum()) for i,l in enumerate(d['labels'])} for j,g in enumerate(d['goals'])}}
        return out
    arc=d['archived']&(d['year']>=2020)
    return {'overall':stat(np.ones(len(C),bool)),'archived_2020_24':stat(arc),
        'by_year_archived':{str(v):stat(arc&(d['year']==v)) for v in range(2020,2025)},
        'by_phase':{str(p):stat(d['phase']==p) for p in np.unique(d['phase'])},
        'by_period':{'2006_2015':stat(d['year']<2016),'2016_2019':stat((d['year']>=2016)&(d['year']<=2019)),'2020_2024_archived':stat(arc)}}
class Test(unittest.TestCase):
    def test_sequence(self):
        end=np.arange(1,45)*15*raw15.M;F=np.arange(44*15).reshape(44,15).astype(float)
        a,n=seq(end,F,44*15*raw15.M);self.assertEqual(n,15)
        for k in range(15):
            np.testing.assert_array_equal(a[14-k:29-k],raw15.window(end,F,(44-k)*15*raw15.M))
    def test_gap(self):
        end=np.arange(1,45)*15*raw15.M;F=np.ones((44,15));F[16]=np.nan
        a,n=seq(end,F,44*15*raw15.M)
        self.assertEqual(n,12);self.assertTrue(np.isfinite(a[-(14+n):]).all())
    def test_no_image(self):
        end=np.arange(1,45)*15*raw15.M;F=np.ones((44,15));F[42]=np.nan
        a,n=seq(end,F,44*15*raw15.M);self.assertEqual(n,0);self.assertTrue(np.isnan(a).all())
def main():
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--inventory',action='store_true');p.add_argument('--panel',type=Path);p.add_argument('--input',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    integrity()
    if a.self_test:
        unittest.main(argv=['inventario_secuencias.py'],verbosity=2);return
    if not a.inventory or not all((a.panel,a.input,a.out)) or a.out.exists():p.error('explicit --inventory, paths, new out')
    d=read(a.input);t,b=c122.panel(a.panel);S,C,nb=extract(t,b,d)
    if (C>=1).sum()!=23253 or ((C>=1)&d['archived']&(d['year']>=2020)).sum()!=6169:raise ValueError('B0E coverage parity')
    a.out.mkdir(parents=True);f=a.out/'secuencias_RAW15.npz'
    np.savez_compressed(f,S=S,C=C,**{k:d[k] for k in ['Y','year','start','end','phase','archived','goals','labels','features']})
    result=dict(stage='R17.3-C4A',status='INVENTORY_COMPLETE_NO_TRAINING',shape=list(S.shape),raw15_parity=len(S),
        m15_complete=nb,lengths=LENGTHS,source_sha256=DSHA,output_sha256=c122.sha(f),script_sha256=c122.sha(Path(__file__)),holdout_accessed=False,**summary(d,C))
    (a.out/'informe_R17_3_C4A.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    def compact(o):return {'phases':o['phases'],**{str(k):{j:o[str(k)][j] for j in ['n','coverage']} for k in LENGTHS}}
    print(json.dumps({k:result[k] for k in ['stage','status','shape','raw15_parity','output_sha256']}|{'overall':compact(result['overall']),'archive':compact(result['archived_2020_24']),'by_year':{k:compact(w) for k,w in result['by_year_archived'].items()}},indent=2))
    print('Informe:',a.out/'informe_R17_3_C4A.json')
if __name__=='__main__':main()
