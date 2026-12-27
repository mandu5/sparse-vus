"""Fallback analysis (addendum 4): benchan.analyze unchanged, plus the "faster" rule on CPU time, the main clock here.
usage: benchan_busy.py bench_busy.jsonl out.json"""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from benchan import analyze,COMP
def busy(R):
    o=analyze(R); T=('t1','t2','t3'); f=lambda c:all(o[f'cpu|{c} / ours_all_pr'][t] and o[f'cpu|{c} / ours_all_pr'][t][1]>1 for t in T)
    o['clock']='cpu'; o['wall_faster_in_all_terciles']=o.pop('faster_in_all_terciles'); o['wall_FASTER_unqualified']=o.pop('FASTER_unqualified')
    o['faster_in_all_terciles']={c:bool(f(c)) for c in COMP}; o['FASTER_unqualified']=all(o['faster_in_all_terciles'].values())
    return o
if __name__=='__main__': json.dump(busy([json.loads(l) for l in open(sys.argv[1])]),open(sys.argv[2],'w'),indent=1); print('benchan_busy done')
