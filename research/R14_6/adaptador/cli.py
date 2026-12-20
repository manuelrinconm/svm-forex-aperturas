"""Offline technical interface. Not a data acquisition or trading service."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from registro import Ledger
def ns(text):
    t=pd.Timestamp(text)
    if t.tzinfo is None:raise ValueError('timestamp must include offset')
    return int(t.tz_convert('UTC').value)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--technical-only',action='store_true',required=True)
    p.add_argument('--db',type=Path,required=True);p.add_argument('--model',type=Path,required=True);p.add_argument('--weights-sha',required=True)
    sub=p.add_subparsers(dest='cmd',required=True)
    for name in ('init','step'):
        a=sub.add_parser(name);a.add_argument('--t',type=Path,required=True);a.add_argument('--b',type=Path,required=True);a.add_argument('--now',required=True)
        if name=='init':
            a.add_argument('--seed',type=Path,required=True);a.add_argument('--seed-sha',required=True);a.add_argument('--prefix-sha',required=True)
        else:a.add_argument('--segment',type=Path,required=True);a.add_argument('--segment-sha',required=True);a.add_argument('--clock',required=True,choices=['Europe/Helsinki/EET-start'])
    sub.add_parser('verify')
    a=p.parse_args();l=Ledger(a.db,a.model,a.weights_sha)
    try:
        if a.cmd=='verify':r=l.verify()
        else:
            t=np.load(a.t,mmap_mode='r',allow_pickle=False);b=np.load(a.b,mmap_mode='r',allow_pickle=False)
            if a.cmd=='init':r=l.init(a.seed,a.seed_sha,t,b,ns(a.now),source_anchor=a.prefix_sha)
            else:r=l.step_csv(t,b,ns(a.now),raw=a.segment.read_bytes(),expected_sha=a.segment_sha,clock=a.clock)
        print(json.dumps(r,indent=2))
    finally:l.close()
if __name__=='__main__':main()
