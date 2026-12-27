"""Fallback benchmark (addendum 4), bench.py with two changes: a pair starts only below MAXLOAD, and the method order
is reversed on alternate runs. Same 200 pairs, one thread, median of 3. usage: bench_busy.py W out.jsonl MAXLOAD"""
import sys,os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMBA_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ[k]='1'
W,out=sys.argv[1:3]; MAXLOAD=float(sys.argv[3])
sys.path[:0]=[W+'/code',os.path.expanduser('~/Documents/GitHub/sparse-vus-v040/src'),W+'/src/TSB-AD',W+'/src/fastvus/src']
import json,time,numpy as np,pandas as pd
from sparse_vus.radix import sparse_pr_radix_jit,sparse_vus_radix_jit
from sparse_vus.sampling import sampled_pr_radix_jit
from autovus.fastvus import FastVUS
from TSB_AD.evaluation.basic_metrics import generate_curve
from detectors import FINAL
rows=[r for r in map(json.loads,open(W+'/runs/gen.jsonl')) if 'ok' in r]
rows.sort(key=lambda r:(r['n'],r['series'],FINAL.index(r['det'])))
rng=np.random.default_rng(20261225); parts=np.array_split(np.arange(len(rows)),10)
pick=[(d,rows[i]) for d,p in enumerate(parts) for i in rng.choice(p,20,replace=False)]
small=[i for i,(d,r) in enumerate(pick) if r['n']<=20000]; orig=set(rng.choice(small,min(40,len(small)),replace=False).tolist())
y=np.zeros(500,np.int64); y[50:60]=1; s=np.random.default_rng(0).normal(size=500)
sparse_pr_radix_jit(y,s,256); sparse_vus_radix_jit(y,s,256); sampled_pr_radix_jit(y,s,256,250)
def mem(y,s,K):  # predicted peak bytes of the dense arrays
    reach=130; e=np.flatnonzero(np.diff(np.r_[0,y,0])); m=np.zeros(len(y)+1,int)
    for a,b in e.reshape(-1,2): m[max(a-reach,0)]+=1; m[min(b+reach,len(y))]-=1
    T=int((np.cumsum(m)[:-1]>0).sum()); k=min(K,len(np.unique(s[np.cumsum(m)[:-1]>0])))
    return 9.*k*T+8.*129*T+32.*129*k
done={(r['series'],r['det']) for r in map(json.loads,open(out))} if os.path.exists(out) else set()
F=open(out,'a',buffering=1)
for i,(dec,r) in enumerate(pick):
    if (r['series'],r['det']) in done: continue
    while os.path.exists('/tmp/hitingle-measuring') or os.path.exists(W+'/PAUSE') or os.getloadavg()[0]>=MAXLOAD: time.sleep(10)
    y=pd.read_csv(f"{W}/data/U/TSB-AD-U/{r['series']}")['Label'].to_numpy(np.int64); s=np.load(f"{W}/runs/scores/{r['series'][:-4]}__{r['det']}.npy")
    M={'ours_all_pr':lambda:sparse_pr_radix_jit(y,s,256),'ours_all_both':lambda:sparse_vus_radix_jit(y,s,256),'ours_250_pr':lambda:sampled_pr_radix_jit(y,s,256,250)}
    skip=[]
    for n,K in (('fast_250_pr',250),('fast_2000_pr',2000),('fast_all_pr',None)):
        if mem(y,s,K or 10**9)>1.5e9: skip.append(n)
        else: M[n]=lambda K=K:FastVUS(L=128,max_thresholds=K).compute(y,s)
    if mem(y,s,2000)<=1.5e9: M['fast_2000_both']=lambda:FastVUS(L=128).compute(y,s,metric='both')
    if i in orig: M['orig_250_both']=lambda:generate_curve(y,s,256,'opt',250)[-1]
    ks=list(M); w={k:[] for k in ks}; c={k:[] for k in ks}; v={}; l0=os.getloadavg()[0]
    for rep in range(3):
        for k in (ks if (i+rep)%2==0 else ks[::-1]):
            if k=='orig_250_both' and rep: continue
            a,b=time.perf_counter(),time.process_time(); x=M[k](); w[k].append(time.perf_counter()-a); c[k].append(time.process_time()-b)
            v[k]=[float(z) for z in x] if isinstance(x,tuple) else float(x)
    F.write(json.dumps(dict(series=r['series'],det=r['det'],decile=dec,n=len(y),events=int((np.diff(np.r_[0,y])==1).sum()),anom=int(y.sum()),uniq=len(np.unique(s)),load=l0,load_end=os.getloadavg()[0],skip=skip,wall={k:float(np.median(z)) for k,z in w.items()},cpu={k:float(np.median(z)) for k,z in c.items()},val=v))+'\n')
print('bench done')
