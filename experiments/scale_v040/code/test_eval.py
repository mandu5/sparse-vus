"""Known-answer check of evalpair against the unmodified upstream evaluators, plus negatives."""
import sys,os; W=sys.argv[1]
sys.path[:0]=[W+'/code',os.path.expanduser('~/Documents/GitHub/sparse-vus-v040/src'),W+'/src/TSB-AD']
import numpy as np
from evalpair import evaluate
from TSB_AD.evaluation.basic_metrics import basic_metricor, generate_curve
rng=np.random.default_rng(7); G=basic_metricor(); worst=dict(rf=0,p250=0,pall=0,roc=0); n=0; neg=0
for it in range(60):
    T=int(rng.integers(300,1500)); y=np.zeros(T,int)
    for _ in range(rng.integers(1,6)):
        a=rng.integers(0,T-40); y[a:a+rng.integers(1,40)]=1
    s=rng.normal(size=T)+y*rng.uniform(0,2)
    if it%3==0: s=np.round(s,1)
    if it%3==1: s=np.convolve(s,np.ones(9)/9,'same')
    L=int(rng.integers(5,60)); e=evaluate(y,s,{'w':L})
    rf=G.metric_RF1(y,s)
    roc2=generate_curve(y,s,L,'opt',250); o250=roc2[-1]
    oall=generate_curve(y,s,L,'opt',T); 
    bf=0.
    for t in np.unique(s)[:-1]:
        try: f=G.metric_RF1(y,s,preds=(s>t).astype(int))
        except Exception: continue
        bf=max(bf,f)
    worst['rf']=max(worst['rf'],abs(rf-e['rf_100']),abs(bf-e['rf_all'])); worst['p250']=max(worst['p250'],abs(o250-e['pr_w_250']))
    worst['pall']=max(worst['pall'],abs(oall[-1]-e['pr_w_all'])); worst['roc']=max(worst['roc'],abs(oall[-2]-e['roc_w_all']))
    neg+=abs(o250-e['pr_w_all'])>1e-6; n+=1
print(n,worst,'cases where 250 differs from all by >1e-6:',neg)
assert max(worst.values())<1e-9 and neg>0
