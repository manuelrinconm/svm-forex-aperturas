"""Recovery check: only replay prior closed B for row-level identity, never C or B inference."""
import argparse, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--b',type=Path,required=True);a=p.parse_args()
    sys.path.insert(0,str(a.b.resolve()));import experimento as base
    assert base.sha(a.b/'experimento.py')=='fcbfed552c8a31d8f720f4700b58b478b7354b5bfc42b73e91a9dfb98be802b5'
    receipt=json.loads((a.root/'recovery_receipt.json').read_text())
    assert receipt['prediction_exact'] and receipt['bar_count']==3367239 and receipt['phase_parity']==11237
    # Only historical matrix length/identities differ. The verifier still enforces all other hashes.
    old=dict(base.HASHES)
    for name in ('R12_2/tmp/t.npy','R12_2/tmp/b.npy'):
        new=receipt['hashes'][name];assert base.sha(a.root/name)==new;base.HASHES[name]=new
    rows,ledger=base.replay(a.root)
    assert len(ledger)==25264 and len(rows)==25264*4
    pd.testing.assert_frame_equal(ledger,pd.read_csv(a.b/'resultados/ledger.csv'),check_exact=True)
    oldrows=pd.read_csv(a.b/'resultados/perdidas.csv')
    np.testing.assert_array_equal(rows.columns,oldrows.columns)
    errors={}
    for k in rows:
        if pd.api.types.is_float_dtype(rows[k]):
            x=rows[k].to_numpy();y=oldrows[k].to_numpy()
            np.testing.assert_array_equal(np.isfinite(x),np.isfinite(y))
            np.testing.assert_allclose(x,y,rtol=0,atol=1e-12,equal_nan=True)
            errors[k]=float(np.nanmax(np.abs(x-y)))
        else: np.testing.assert_array_equal(rows[k],oldrows[k])
    a_error=base.check_parity(rows,a.root)
    result=dict(status='PASS',emissions=len(ledger),loss_rows=len(rows),max_abs_B=errors,max_abs_A=a_error,old_inputs=old,reconstructed_inputs=base.HASHES)
    (a.root/'parity_receipt.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
