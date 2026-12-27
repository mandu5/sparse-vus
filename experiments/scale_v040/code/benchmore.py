"""Descriptive extras for the benchmark, written after its registered analysis. usage: benchmore.py bench.jsonl out.json"""
import sys,os,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from benchan import analyze,COMP
R=[json.loads(l) for l in open(sys.argv[1])]; A='ours_all_pr'; o={}
o['slower_than_fastvus']={c:dict(pairs=sum(r['wall'][c]<r['wall'][A] for r in R if c in r['wall']),n=sum(c in r['wall'] for r in R),min_ratio=min(r['wall'][c]/r['wall'][A] for r in R if c in r['wall'])) for c in COMP}
o['median_ms']={k:1e3*float(np.median([r['wall'][k] for r in R if k in r['wall']])) for k in (A,'ours_250_pr',*COMP,'orig_250_both')}
o['pairs_recorded_at_load_4_or_more']=sum(r['load']>=4 for r in R)
q=analyze([r for r in R if r['load']<4]); o['without_those']={'FASTER_unqualified':q['FASTER_unqualified'],**{k:v for k,v in q.items() if k.startswith('wall|') and k.endswith(A)}}
k=[r for r in R if 'fast_all_pr' in r['val']]; p=lambda e:dict(n=len(e),**dict(zip(('p50','p95','max'),map(float,np.percentile(e,[50,95,100])))))
o['error_of_250_against_own_full']={'fastvus_cap':p([abs(r['val']['fast_250_pr']-r['val']['fast_all_pr']) for r in k]),'uniform_rank_grid':p([abs(r['val']['ours_250_pr']-r['val'][A]) for r in k])}
json.dump(o,open(sys.argv[2],'w'),indent=1); print(json.dumps(o,indent=1))
