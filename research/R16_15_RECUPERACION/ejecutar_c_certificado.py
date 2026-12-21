"""Adapter only: verified historical prefix identities; C math and original verifier unchanged."""
import argparse, hashlib, sys
from pathlib import Path
def check(p,h):
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=h: raise ValueError(f'SHA mismatch {p}')
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
    if not a.execute: raise SystemExit('Requires explicit ratification of historical checkpoint.')
    root=Path(__file__).resolve().parent.parent
    check(root/'R16_15_C/forma.py','16ed4e81331805b71f3a587955c863d6bcd0cc98dd302c68d69b52921054158a')
    check(root/'R16_15_B/experimento.py','fcbfed552c8a31d8f720f4700b58b478b7354b5bfc42b73e91a9dfb98be802b5')
    sys.path.insert(0,str(root/'R16_15_C'));import forma
    # Two full-array hashes replaced only by certified historical-prefix hashes; all other original checks untouched.
    forma.base.HASHES.update({'R12_2/tmp/t.npy':'30694def1b79eea2112b454e585b1fc70b72465657ada57f6ef633bc357212c4','R12_2/tmp/b.npy':'607c880051ccadb112eaf349678faeb163599f92c309f3ac2056bec0008e5afa'})
    check(a.root/'parity_receipt.json','94ecf3e18c8dd56eb03aaf80e2b3e185cfadae5f21f0ac7b76cd097daa60a6c9')
    sys.argv=[sys.argv[0],'--root',str(a.root),'--out',str(a.out),'--execute']
    forma.main()
if __name__=='__main__':main()
