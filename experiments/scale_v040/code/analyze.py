"""Frozen analysis. usage: analyze.py W -> runs/summary.json ; analyze.py selftest"""
import sys,os,json,collections
import numpy as np
TAU=.01
def group(series,corpus): return series.split('/')[0] if corpus=='A' else series.split('_')[1]
def table(rows,dets,key):
    S=sorted({r['series'] for r in rows}); si={s:i for i,s in enumerate(S)}; di={d:i for i,d in enumerate(dets)}
    M=np.full((len(S),len(dets)),np.nan)
    for r in rows:
        if r['det'] in di and key in r: M[si[r['series']],di[r['det']]]=r[key]
    return S,M
def losses(coarse,full):
    """Loss = best full value minus full value of the coarse winner. Coarse ties go to the
    detector listed first; worst and best tie choices are also returned. NaN = no score."""
    out=[]
    for c,f in zip(coarse,full):
        ok=np.isfinite(c)&np.isfinite(f)
        if ok.sum()<2: out.append((np.nan,)*3); continue
        c,f=c[ok],f[ok]; w=np.flatnonzero(c==c.max()); out.append((f.max()-f[w[0]],f.max()-f[w].min(),f.max()-f[w].max()))
    return np.array(out).reshape(-1,3)
def ranks(M):
    """Mean over series of the average-tie rank, rank 1 = largest. NaN ranks last (tied)."""
    from scipy.stats import rankdata
    return np.mean([rankdata(-np.where(np.isfinite(m),m,-1.)) for m in M],0)
def selection(rows,dets,corpus,coarse,full,B=2000):
    S,c=table(rows,dets,coarse); _,f=table(rows,dets,full)
    l=losses(c,f); ok=np.isfinite(l[:,0]); g=np.array([group(s,corpus) for s in S]); hit=ok&(l[:,0]>=TAU)
    if not ok.any(): return dict(series=0)
    rng=np.random.default_rng(20261225); fam=sorted(set(g[ok])); idx=[np.flatnonzero(ok&(g==k)) for k in fam]; bs=[]
    for _ in range(B):
        j=np.concatenate([idx[i] for i in rng.integers(0,len(fam),len(fam))]); bs.append(hit[j].mean())
    cov=np.isfinite(c).all(0)&np.isfinite(f).all(0); D=np.array(dets)
    r=dict(series=int(ok.sum()),pairs=int((np.isfinite(c)&np.isfinite(f)).sum()),groups=len(fam),hit=int(hit.sum()),share=float(hit.sum()/ok.sum()),
      ci95_cluster=[float(x) for x in np.percentile(bs,[2.5,97.5])],hit_groups=sorted(set(g[hit])),
      share_macro=float(np.mean([hit[i].mean() for i in idx])),share_worst_tie=float((l[ok,1]>=TAU).mean()),share_best_tie=float((l[ok,2]>=TAU).mean()),
      any_loss=float((l[ok,0]>1e-12).mean()),loss_median=float(np.median(l[ok,0])),loss_max=float(l[ok,0].max()),
      value_gap=dict(zip(('p50','p95','p99','max'),(float(x) for x in np.nanpercentile(np.abs(f-c),[50,95,99,100])))))
    for tag,m in (('complete',cov),('all_failed_last',np.ones(len(D),bool))):
        if m.sum()<2: continue
        a,b=ranks(c[:,m]),ranks(f[:,m]); from scipy.stats import kendalltau
        r['rank_'+tag]=dict(detectors=int(m.sum()),coarse_first=str(D[m][a.argmin()]),full_first=str(D[m][b.argmin()]),
          first_changes=bool(a.argmin()!=b.argmin()),coarse_top3=[(str(D[m][i]),round(float(a[i]),3)) for i in np.argsort(a)[:3]],
          full_top3=[(str(D[m][i]),round(float(b[i]),3)) for i in np.argsort(b)[:3]],kendall=float(kendalltau(a,b)[0]))
    return r
def revive(r): 
    c1=r['rank_complete']['first_changes']; c2=r['share']>=.10 and len(r['hit_groups'])>=3
    return dict(c1_first_changes=c1,c2_loss=c2,revived=bool(c1 or c2))
def main(W):
    sys.path.insert(0,W+'/code'); from detectors import MAIN
    load=lambda p:[r for r in map(json.loads,open(p)) if 'fail' not in r]
    B=load(W+'/runs/evalB.jsonl'); A=load(W+'/runs/evalA.jsonl')
    names=lambda p:{l.strip() for l in open(p) if l.strip()}
    eva={x[:-4] for x in names(W+'/src/TSB-AD/Datasets/File_List/TSB-AD-U-Eva.csv') if x.endswith('.csv')}
    before={x.removesuffix('.csv') for x in names(W+'/prior/tsbadu_named_before.txt')}; ab=names(W+'/prior/msad_measured_before.txt')
    Ds='AE CNN HBOS IFOREST IFOREST1 LOF LSTM MP NORMA OCSVM PCA POLY'.split()
    k=lambda r:r['series'][:-4]
    subs={'B_eva350':('B',[r for r in B if k(r) in eva]),'B_all':('B',B),'B_not_eva':('B',[r for r in B if k(r) not in eva]),
      'B_never_named':('B',[r for r in B if k(r) not in before]),'A_all':('A',A),'A_not_measured_before':('A',[r for r in A if r['series'] not in ab])}
    mets={'rangeF1_100':('rf_100','rf_all'),'vuspr_tsb_250':('pr_tsb_250','pr_tsb_all'),'vuspr_256_250':('pr_256_250','pr_256_all'),'vuspr_40_250':('pr_40_250','pr_40_all')}
    out={'pairs':{'A':len(A),'B':len(B),'B_main':sum(r['det'] in MAIN for r in B),'series_A':len({r['series'] for r in A}),'series_B':len({r['series'] for r in B})}}
    for s,(c,rows) in subs.items():
        for m,(a,b) in mets.items(): out[f'{s}|{m}']=selection(rows,MAIN if c=='B' else Ds,c,a,b)
    out['DECISION_revive_rangeF1_eva350']=revive(out['B_eva350|rangeF1_100'])
    json.dump(out,open(W+'/runs/summary.json','w'),indent=1); print(json.dumps(out['pairs']),json.dumps(out['DECISION_revive_rangeF1_eva350']))
def selftest():
    # 10 series in 5 groups; coarse picks b on 2 series that cost .02 and .005
    rows=[]
    for i in range(10):
        a=dict(series=f'{i:03d}_G{i%5}_x.csv',det='a',c=.5,f=.5); b=dict(a,det='b',c=.4,f=.4)
        if i==0: b.update(c=.6); b['f']=.48
        if i==1: b.update(c=.6); b['f']=.495
        rows+=[a,b]
    r=selection(rows,['a','b'],'B','c','f',50); assert r['hit']==1 and r['series']==10 and r['hit_groups']==['G0'] and abs(r['loss_max']-.02)<1e-12
    assert not r['rank_complete']['first_changes'] and revive(r)=={'c1_first_changes':False,'c2_loss':False,'revived':False}
    for x in rows:
        if x['det']=='b' and int(x['series'][:3])<6: x['c']=.9
    r=selection(rows,['a','b'],'B','c','f',50); v=revive(r); assert v['c1_first_changes'] and v['c2_loss'] and r['hit']==5 , r
    assert np.allclose(ranks(np.array([[.3,.3,np.nan]])),[1.5,1.5,3]); l=losses(np.array([[1,1,0.]]),np.array([[.2,.9,.95]])); assert np.allclose(l,[[.75,.75,.05]])
    print('selftest ok')
if __name__=='__main__': selftest() if sys.argv[1]=='selftest' else main(sys.argv[1])
