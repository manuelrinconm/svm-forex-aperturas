"""Post-execution descriptive diagnostics only; no parameter or gate adjustment."""
from pathlib import Path
import json
import numpy as np,pandas as pd
r=Path(__file__).resolve().parent/'resultados'
df=pd.read_csv(r/'perdidas.csv'); ledger=pd.read_csv(r/'ledger.csv')
assert len(ledger)==25264 and ledger.status.eq('EMITTED').all() and not ledger.duplicated(['row_id','h']).any()
assert len(df)==101056 and not df.duplicated(['row_id','h','model']).any()
assert set(df.year)==set(range(2020,2025))
base=pd.read_csv(r.parent.parent/'R16_15_B/resultados/perdidas.csv')
cols=['row_id','h','model'];common=base[base.model!='COND_SCALE'].set_index(cols).sort_index();actual=df[df.model!='COND_SHAPE'].set_index(cols).sort_index()
pd.testing.assert_index_equal(common.index,actual.index)
parity={}
for k in ('joint','delta','crps','pA','pB','obsA','obsB'):
    np.testing.assert_allclose(common[k],actual[k],rtol=0,atol=1e-12,equal_nan=True)
    parity[k]=float(np.nanmax(np.abs(common[k]-actual[k])))
metrics=['joint','delta','crps','shape_crps','future_joint','pA','pB','obsA','obsB']
for label,keys in [('resumen_anual',['year','h','model']),('resumen_fase',['phase','h','model']),('resumen_global',['h','model'])]:
    df.groupby(keys)[metrics].mean().reset_index().to_csv(r/(label+'.csv'),index=False)
c=df[df.model=='COND_SHAPE']
c.groupby(['h','active_bins']).size().rename('n').reset_index().to_csv(r/'estratos_activos.csv',index=False)
c.groupby(['year','h','active_bins']).size().rename('n').reset_index().to_csv(r/'estratos_anuales.csv',index=False)
c.groupby(['phase','h','active_bins']).size().rename('n').reset_index().to_csv(r/'estratos_fase.csv',index=False)
(r/'paridad_controles_B.json').write_text(json.dumps(parity,indent=2))
print(json.dumps(parity),flush=True)
