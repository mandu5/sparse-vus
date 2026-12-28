"""Frozen benchmark analysis. usage: benchan.py bench.jsonl out.json | benchan.py selftest"""
import sys,json,numpy as np
COMP=('fast_250_pr','fast_2000_pr','fast_all_pr')
def med_ci(r,g,B=2000):
    """Median with a series-cluster bootstrap 95% interval."""
    r=np.asarray(r,float); u,ix=np.unique(np.asarray(g),return_inverse=True); by=[np.flatnonzero(ix==i) for i in range(len(u))]; rng=np.random.default_rng(20261225)
    b=[np.median(r[np.concatenate([by[i] for i in rng.integers(0,len(u),len(u))])]) for _ in range(B)]
    return [float(np.median(r)),*map(float,np.percentile(b,[2.5,97.5])),len(r)]
def analyze(R):
    n=np.array([r['n'] for r in R]); order=np.argsort(n,kind='stable'); out={'pairs':len(R),'load_median':float(np.median([r['load'] for r in R])),'load_max':float(max(r['load'] for r in R))}
    T=[[R[i] for i in p] for p in np.array_split(order,3)]; out['tercile_lengths']=[[min(r['n'] for r in t),max(r['n'] for r in t)] for t in T]
    pairs=[('ours_all_pr',c) for c in COMP]+[('ours_250_pr','fast_250_pr'),('ours_all_both','fast_2000_both'),('ours_all_both','orig_250_both')]
    for clock in ('wall','cpu'):
        for a,c in pairs:
            q=[]
            for t in T+[R]:
                k=[r for r in t if c in r[clock]]
                q.append(med_ci([r[clock][c]/r[clock][a] for r in k],[r['series'] for r in k]) if len(k)>1 else None)
            out[f'{clock}|{c} / {a}']=dict(t1=q[0],t2=q[1],t3=q[2],all=q[3])
    f=lambda c:all(out[f'wall|{c} / ours_all_pr'][t] and out[f'wall|{c} / ours_all_pr'][t][1]>1 for t in ('t1','t2','t3'))
    out['faster_in_all_terciles']={c:bool(f(c)) for c in COMP}; out['FASTER_unqualified']=all(out['faster_in_all_terciles'].values())
    out['skipped']={c:sum(c in r['skip'] for r in R) for c in COMP}
    q=lambda e:dict(n=len(e),**dict(zip(('p50','p95','max'),map(float,np.percentile(e,[50,95,100]))))) if len(e) else None
    has=[r for r in R if 'fast_all_pr' in r['val']]
    out['fastvus_error']={c:q([abs(r['val'][c]-r['val']['fast_all_pr']) for r in has if c in r['val']]) for c in COMP[:2]}
    out['ours_250_error']=q([abs(r['val']['ours_250_pr']-r['val']['ours_all_pr']) for r in R])
    out['definition_gap']=q([abs(r['val']['fast_all_pr']-r['val']['ours_all_pr']) for r in has])
    o=[r for r in R if 'orig_250_both' in r['val']]; out['ours250_minus_original250']=q([abs(np.ravel(r['val']['orig_250_both'])[-1]-r['val']['ours_250_pr']) for r in o])
    return out
def selftest():
    R=[]
    for i in range(30):
        w=dict(ours_all_pr=1.,ours_all_both=1.,ours_250_pr=1.,fast_250_pr=2.,fast_2000_pr=4.,fast_2000_both=4.,fast_all_pr=.5 if i<10 else 8.)
        if i>=25: w.pop('fast_all_pr')
        v=dict.fromkeys(w,.5); v['fast_250_pr']=.6; R.append(dict(series=str(i),n=100+i,load=1.,skip=[] if i<25 else ['fast_all_pr'],wall=w,cpu=w,val=v))
    o=analyze(R); assert o['faster_in_all_terciles']==dict(fast_250_pr=True,fast_2000_pr=True,fast_all_pr=False) and not o['FASTER_unqualified'], o
    assert o['wall|fast_250_pr / ours_all_pr']['t1'][:3]==[2,2,2] and o['skipped']['fast_all_pr']==5 and abs(o['fastvus_error']['fast_250_pr']['max']-.1)<1e-12 and o['fastvus_error']['fast_250_pr']['n']==25
    print('benchan selftest ok')
if __name__=='__main__':
    if sys.argv[1]=='selftest': selftest()
    else:
        o=analyze([json.loads(l) for l in open(sys.argv[1])]); json.dump(o,open(sys.argv[2],'w'),indent=1); print(json.dumps(o,indent=1))
