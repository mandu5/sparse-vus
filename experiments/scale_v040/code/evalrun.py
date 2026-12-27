"""Evaluate corpus B (own TSB-AD scores) or A (public MSAD scores). Resumable.
usage: evalrun.py W B|A out.jsonl [follow]"""
import sys,os,json,time,glob,zipfile,io
W,which,out=sys.argv[1:4]; follow=len(sys.argv)>4
os.environ['NUMBA_NUM_THREADS']='1'
sys.path[:0]=[W+'/code',os.path.expanduser('~/Documents/GitHub/sparse-vus-v040/src'),W+'/src/TSB-AD']
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from evalpair import evaluate
from TSB_AD.utils.slidingWindows import find_length_rank
done=set()
if os.path.exists(out): done={(r['series'],r['det']) for r in map(json.loads,open(out))}
F=open(out,'a',buffering=1)
def pause():
    while os.path.exists('/tmp/hitingle-measuring') or os.path.exists(W+'/PAUSE'): time.sleep(20)
def emit(series,det,y,s,w):
    r=dict(series=series,det=det,n=len(y),events=int((np.diff(np.r_[0,y])==1).sum()),anom=int(y.sum()),wtsb=w)
    try: r.update(evaluate(y,s,{'tsb':w,'256':256,'40':40}))
    except Exception as e: r['fail']=repr(e)[:200]
    F.write(json.dumps(r)+'\n')
def window(x): 
    v=find_length_rank(x.reshape(-1,1),rank=1); return int(v)
if which=='B':
    log=W+'/runs/gen.jsonl'; pos=0; cache=(None,)*3
    while True:
        end=False
        with open(log) as h:
            h.seek(pos); lines=h.readlines(); pos=h.tell()
        if lines and not lines[-1].endswith('\n'): pos-=len(lines.pop().encode())
        for l in lines:
            g=json.loads(l)
            if 'fail' in g or (g['series'],g['det']) in done: continue
            pause(); p=f"{W}/data/U/TSB-AD-U/{g['series']}"
            if cache[0]!=p:
                d=pd.read_csv(p).dropna(); cache=(p,d['Label'].astype(int).to_numpy(),window(d.iloc[:,0].to_numpy(float)))
            emit(g['series'],g['det'],cache[1],np.load(f"{W}/runs/scores/{g['series'][:-4]}__{g['det']}.npy"),cache[2])
        if not follow or os.path.exists(W+'/runs/gen.done') and not lines: break
        time.sleep(5)
else:
    z=zipfile.ZipFile(W+'/dl/msad/TSB.zip'); names=set(z.namelist())
    data=sorted(n for n in names if n.startswith('TSB/data/') and n.endswith('.out'))
    D='AE CNN HBOS IFOREST IFOREST1 LOF LSTM MP NORMA OCSVM PCA POLY'.split()
    inv=[]
    for f in data:
        _,_,g,b=f.split('/',3); k=g+'/'+b
        have=[f'TSB/scores/{g}/{d}/score/{b}' for d in D]
        miss=[d for d,h in zip(D,have) if h not in names]
        if miss: inv.append(dict(series=k,skip='missing '+','.join(miss))); continue
        if all((k,d) in done for d in D): continue
        a=pd.read_csv(z.open(f),header=None).to_numpy(float)
        y=a[:,1].astype(int)
        if not (set(np.unique(y))<={0,1}) or y.min()==y.max(): inv.append(dict(series=k,skip='single class or non-binary label')); continue
        w=window(a[:,0])
        for d,h in zip(D,have):
            if (k,d) in done: continue
            pause()
            s=pd.read_csv(z.open(h),header=None).to_numpy(float).ravel()
            if len(s)!=len(y) or not np.isfinite(s).all(): F.write(json.dumps(dict(series=k,det=d,n=len(y),fail=f'len {len(s)} finite {bool(np.isfinite(s).all())}'))+'\n'); continue
            emit(k,d,y,s,w)
    json.dump(inv,open(W+'/runs/msad_skipped.json','w'),indent=0)
print('eval done',which)
