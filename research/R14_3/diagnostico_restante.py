"""Post hoc descriptive supplementary diagnostic; no change to gates."""
import sys
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parent))
from seleccion_objetivos import selection
root=Path(__file__).resolve().parent/'resultados'
df=pd.read_csv(root/'predicciones.csv.gz')
rows=[]
for (h,j),z in df[df.task=='CLEAN'].groupby(['horizon','goal']):
    p=selection(z);p=p[(p.year>=2021)&p.HIST_TRAY_sel].copy()
    p['side']=np.where(p.HIST_TRAY_side==0,'U','D')
    q=p.merge(z[['row_id','side','delta']],on=['row_id','side'],validate='one_to_one')
    a=j-q.delta;assert (a>0).all()
    rows.append(dict(horizon=h,goal=j,n=len(q),remaining_P25=a.quantile(.25),remaining_P50=a.median(),remaining_P75=a.quantile(.75),remaining_mean=a.mean(),remaining_ge10=(a>=10).mean(),remaining_ge20=(a>=20).mean(),remaining_ge30=(a>=30).mean()))
pd.DataFrame(rows).to_csv(root/'restante_descriptivo.csv',index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
