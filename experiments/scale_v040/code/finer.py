"""Exploratory, after the registered result: does a 1,000 or 2,000 point rank grid close the VUS-PR gap on corpus B?
usage: finer.py W run | finer.py W analyze   (one thread, yields to bench: stops when a bench record exists)"""
import sys,os,json,time
os.environ['NUMBA_NUM_THREADS']='1'
W=sys.argv[1]; sys.path[:0]=[W+'/code',os.path.expanduser('~/Documents/GitHub/sparse-vus-v040/src')]
import numpy as np,pandas as pd
from detectors import MAIN
O=W+'/runs/finer.jsonl'
if sys.argv[2]=='run':
    from sparse_vus.sampling import sampled_pr_radix_jit as f
    B=[r for r in map(json.loads,open(W+'/runs/evalB.jsonl')) if 'fail' not in r and r['det'] in MAIN]
    done={(r['series'],r['det']) for r in map(json.loads,open(O))} if os.path.exists(O) else set()
    F=open(O,'a',buffering=1); last=None
    for r in B:
        if (r['series'],r['det']) in done: continue
        while os.path.exists(W+'/PAUSE') or os.path.exists('/tmp/hitingle-measuring') or os.path.exists(W+'/runs/bench.jsonl') and not os.path.exists(W+'/runs/bench_summary.json'): time.sleep(20)
        if last!=r['series']: y=pd.read_csv(f"{W}/data/U/TSB-AD-U/{r['series']}").dropna()['Label'].astype(int).to_numpy(); last=r['series']
        s=np.load(f"{W}/runs/scores/{r['series'][:-4]}__{r['det']}.npy"); w=r['wtsb']
        g={t:float(f(y,s,w,t)) for t in (250,1000,2000)}; assert abs(g[250]-r['pr_tsb_250'])<1e-9,(r['series'],r['det'])
        F.write(json.dumps(dict(series=r['series'],det=r['det'],n=r['n'],anom=r['anom'],pr_1000=g[1000],pr_2000=g[2000],pr_250=g[250],pr_all=r['pr_tsb_all']))+'\n')
    print('done')
else:
    from analyze import *
    R=[json.loads(l) for l in open(O)]; h={r['series']:r['anom']/r['n'] for r in R}; out={}
    for t in (250,1000,2000):
        r=selection(R,MAIN,'B',f'pr_{t}','pr_all'); S,c=table(R,MAIN,f'pr_{t}'); _,a=table(R,MAIN,'pr_all'); l=losses(c,a)[:,0]; q=np.array([h[s] for s in S])
        out[t]=dict(series=r['series'],hit=r['hit'],share=r['share'],ci=r['ci95_cluster'],loss_max=r['loss_max'],gap=r['value_gap'],first=r['rank_complete']['full_first'],below=[[k/t,int((q<k/t).sum()),int((l[q<k/t]>=TAU).sum())] for k in (1,2.5)])
    json.dump(out,open(W+'/runs/finer.json','w'),indent=1); print(json.dumps(out,indent=0))
