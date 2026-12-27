"""Descriptive tables made AFTER seeing the registered result (not a decision). usage: describe.py W"""
import sys,json,collections
import numpy as np
W=sys.argv[1]; sys.path.insert(0,W+'/code'); from detectors import MAIN; from analyze import *
B=[r for r in map(json.loads,open(W+'/runs/evalB.jsonl')) if 'fail' not in r]
eva={x.strip() for x in open(W+'/src/TSB-AD/Datasets/File_List/TSB-AD-U-Eva.csv')}
out={}
for tag,rows in (('eva350',[r for r in B if r['series'] in eva]),('all870',B)):
    for m,(a,b) in {'rf':('rf_100','rf_all'),'vus_tsb':('pr_tsb_250','pr_tsb_all'),'vus_256':('pr_256_250','pr_256_all'),'vus_40':('pr_40_250','pr_40_all')}.items():
        S,c=table(rows,MAIN,a); _,f=table(rows,MAIN,b); l=losses(c,f)[:,0]; g=np.array([group(s,'B') for s in S])
        out[f'{tag}|{m}']={k:[int((l[g==k]>=TAU).sum()),int((g==k).sum())] for k in sorted(set(g))}
        cov=np.isfinite(c).all(0)&np.isfinite(f).all(0); full=np.isfinite(c).all(1)&np.isfinite(f).all(1)
        a1,b1=ranks(c[full]),ranks(f[full]); o=np.argsort(b1)[:3]
        out[f'{tag}|{m}|only series where all 32 scored']=dict(series=int(full.sum()),coarse_first=MAIN[a1.argmin()],full_first=MAIN[b1.argmin()],full_top3=[(MAIN[i],round(float(b1[i]),3)) for i in o],coarse=[round(float(a1[i]),3) for i in o])
        w=f[np.arange(len(f))[:,None],:].reshape(len(f),-1)
        out[f'{tag}|{m}|gap']=dict(under=float(np.nanmean(f-c>1e-12)),over=float(np.nanmean(f-c<-1e-12)),abs_ge_01=float(np.nanmean(np.abs(f-c)[np.isfinite(f-c)]>=.01)),abs_ge_10=float(np.nanmean(np.abs(f-c)[np.isfinite(f-c)]>=.1)))
json.dump(out,open(W+'/runs/describe.json','w'),indent=1)
for k,v in out.items(): print(k,{x:y for x,y in v.items() if not isinstance(y,list) or k.count('|')>1 or y[0]})
