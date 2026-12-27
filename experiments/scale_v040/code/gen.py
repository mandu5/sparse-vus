"""Supervisor: one scorer process, per-pair wall limit and 2 GB limit, resumable.
usage: gen.py W datadir outdir log.jsonl cpu_seconds [order_file]"""
import sys,os,json,time,select,subprocess,psutil,glob
W,data,out,log,TO=sys.argv[1:6]; TO=float(TO); sys.path.insert(0,W+'/code')
from detectors import FINAL
os.makedirs(out,exist_ok=True)
done={(r['series'],r['det']) for r in map(json.loads,open(log))} if os.path.exists(log) else set()
fs=sorted(glob.glob(data+'/*.csv'),key=lambda f:(os.path.getsize(f),f))
def start(): return subprocess.Popen(['nice','-n','19',W+'/venv_det/bin/python','-I',W+'/code/genworker.py',W+'/src/TSB-AD',W+'/code'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(W+'/logs/genworker.err','a'),text=True,bufsize=1)
def pause():
    while os.path.exists('/tmp/hitingle-measuring') or os.path.exists(W+'/PAUSE') or psutil.virtual_memory().available<1.2*2**30: time.sleep(20)
p=None; L=open(log,'a',buffering=1); served=0
for f in fs:
    b=os.path.basename(f)
    for d in FINAL:
        if (b,d) in done: continue
        pause()
        if p is None or p.poll() is not None or served>=400: 
            if p and p.poll() is None: p.stdin.close(); p.wait()
            p=start(); served=0
        served+=1; o=f'{out}/{b[:-4]}__{d}.npy'
        p.stdin.write(json.dumps(dict(csv=f,name=d,out=o))+'\n'); t=time.time(); why=None; q=psutil.Process(p.pid)
        c0=sum(q.cpu_times()[:2]); limit=TO+(60 if served==1 else 0)
        while True:
            if select.select([p.stdout],[],[],.25)[0]:
                l=p.stdout.readline()
                if l: L.write(l)
                else: why='crash'
                break
            try: m=sum(z.memory_info().rss for z in [q]+q.children(True))/2**20
            except psutil.Error: m=0
            try: cpu=sum(q.cpu_times()[:2])-c0
            except psutil.Error: cpu=0
            if m>2048: why='memory'
            elif cpu>limit: why='cpu limit'
            elif time.time()-t>3600: why='wall limit'
            if why: break
        if why:
            try:
                for z in q.children(True)+[q]: z.kill()
            except psutil.Error: pass
            p.wait(); p=None; L.write(json.dumps(dict(series=b,det=d,fail=why,t=round(time.time()-t,1)))+'\n')
open(W+'/runs/gen.done','w').close(); print('gen done')
