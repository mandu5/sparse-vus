"""Persistent scorer. stdin: JSON {csv,name,out}; stdout: one JSON line per task."""
import sys,os,time,json
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ[k]='1'
repo,here=sys.argv[1:3]; sys.path[:0]=[here,repo]
real=os.fdopen(os.dup(1),'w'); os.dup2(os.open(os.devnull,os.O_WRONLY),1)
import random,warnings; warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,torch; torch.set_num_threads(1)
from detectors import C
from TSB_AD import model_wrapper as M
from TSB_AD.HP_list import Optimal_Uni_algo_HP_dict as H
cache=(None,None,None)
for line in sys.stdin:
    q=json.loads(line); fn,kw,tr=C[q['name']]; kw=H[fn] if kw is None else kw
    if cache[0]!=q['csv']:
        d=pd.read_csv(q['csv']).dropna(); cache=(q['csv'],d.iloc[:,:-1].values.astype(float),int(os.path.basename(q['csv']).split('.')[0].split('_')[-3]))
    x,ntr=cache[1].copy(),cache[2]
    random.seed(2026); np.random.seed(2026); torch.manual_seed(2026)
    r=dict(series=os.path.basename(q['csv']),det=q['name'],n=len(x)); t=time.time()
    try:
        f=getattr(M,'run_'+fn); s=np.asarray(f(x[:ntr],x,**kw) if tr else f(x,**kw),np.float64).ravel()
        r['t']=round(time.time()-t,3)
        if len(s)!=len(x): r['fail']=f'length {len(s)}'
        elif not np.isfinite(s).all(): r['fail']='nonfinite'
        else:
            np.save(q['out']+'.tmp.npy',s); os.replace(q['out']+'.tmp.npy',q['out']); r['ok']=1
    except Exception as e: r['fail']=(type(e).__name__+': '+str(e))[:200]; r['t']=round(time.time()-t,3)
    print(json.dumps(r),file=real,flush=True)
