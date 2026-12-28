"""Exact label and value identities between corpora A and B, and duplicate labels within each."""
import sys,json,glob,zipfile,hashlib,os,collections,numpy as np,pandas as pd
W=sys.argv[1]; h=lambda a:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
B={};A={}
for f in glob.glob(W+'/data/U/TSB-AD-U/*.csv'):
    d=pd.read_csv(f).dropna(); B[os.path.basename(f)]=(h(d['Label'].to_numpy(np.int8)),h(np.round(d.iloc[:,0].to_numpy(float),6)))
S={json.loads(l)['series'] for l in open(W+'/runs/evalA.jsonl')}; z=zipfile.ZipFile(W+'/dl/msad/TSB.zip')
for s in S:
    a=pd.read_csv(z.open('TSB/data/'+s),header=None).to_numpy(float); A[s]=(h(a[:,1].astype(np.int8)),h(np.round(a[:,0],6)))
lb={v[0] for v in B.values()}; vb={v[1] for v in B.values()}
o=dict(A=len(A),B=len(B),A_label_in_B=sum(v[0] in lb for v in A.values()),A_value_in_B=sum(v[1] in vb for v in A.values()),unique_labels_A=len({v[0] for v in A.values()}),unique_labels_B=len(lb))
json.dump(o,open(W+'/runs/overlap.json','w')); print(o)
