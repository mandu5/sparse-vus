"""Exploratory, made after the registered result: grid gap by rho = (n/250)/(mean anomaly length + 0) and by
expected grid hits on the anomaly h = 250*anom/n. Bins fixed from the appendix proposition (h<1: the grid can miss
every anomalous point) before reading A. usage: when.py W"""
import sys,json
import numpy as np
W=sys.argv[1]; sys.path.insert(0,W+'/code'); from detectors import MAIN; from analyze import *
Ds='AE CNN HBOS IFOREST IFOREST1 LOF LSTM MP NORMA OCSVM PCA POLY'.split()
E=[0,1,2.5,5,10,25,250.1]; out={}
for c,p,D in (('B','evalB',MAIN),('A','evalA',Ds)):
    rows=[r for r in map(json.loads,open(f'{W}/runs/{p}.jsonl')) if 'fail' not in r and r['det'] in D]
    info={r['series']:(r['n'],r['anom']) for r in rows}
    for m,a,b in (('vus_tsb','pr_tsb_250','pr_tsb_all'),('rf','rf_100','rf_all')):
        S,x=table(rows,D,a); _,y=table(rows,D,b); l=losses(x,y)[:,0]; h=np.array([250*info[s][1]/info[s][0] for s in S]); G=np.array([group(s,c) for s in S]); t=[]
        for lo,hi in zip(E,E[1:]):
            k=(h>=lo)&(h<hi)
            if not k.any(): continue
            g=np.abs(y-x)[k]; g=g[np.isfinite(g)]
            t.append(dict(h=[lo,hi],series=int(k.sum()),groups=len(set(G[k])),hit=int((l[k]>=TAU).sum()),share=float((l[k]>=TAU).mean()),gap_med=float(np.median(g)),gap_p95=float(np.percentile(g,95)),gap_ge_05=float((g>=.05).mean())))
        out[f'{c}|{m}']=t
json.dump(out,open(W+'/runs/when.json','w'),indent=1)
for k,t in out.items():
    print(k)
    for r in t: print('  ',r['h'],r['series'],r['groups'],r['hit'],f"{100*r['share']:.1f}% med {r['gap_med']:.4f} p95 {r['gap_p95']:.3f} >=.05 {100*r['gap_ge_05']:.1f}%")
