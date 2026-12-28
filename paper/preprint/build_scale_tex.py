"""Turn the frozen analysis outputs into LaTeX. usage: build_scale_tex.py summary.json bench_summary.json outdir when.json"""
import json,sys,os
S,B,Q=(json.load(open(p)) for p in sys.argv[1:3]+sys.argv[4:5]); O=sys.argv[3]
pc=lambda x:f'{100*x:.1f}'
def word(r):  # sentence rule fixed in the protocol before any metric was computed
    if r['share']>=.10: return 'often' if len(r['hit_groups'])>=3 else 'in few groups'
    return 'sometimes' if r['share']>=.05 else 'rarely'
SUB=[('B_eva350','TSB-AD-U eval.'),('B_all','TSB-AD-U all'),('B_never_named','\\quad never named'),('A_all','MSAD all'),('A_not_measured_before','\\quad not measured before')]
MET=[('rangeF1_100','Range F1, 100 vs all'),('vuspr_tsb_250','VUS-PR, benchmark width'),('vuspr_256_250','VUS-PR, $L=256$'),('vuspr_40_250','VUS-PR, $L=40$')]
T=[]
for m,name in MET:
    T.append(f'\\multicolumn{{7}}{{l}}{{\\emph{{{name}}}}}\\\\')
    for s,lab in SUB:
        r=S[f'{s}|{m}']; k=r['rank_complete']
        T.append(f"{lab} & {r['series']:,} & {r['hit']} & {pc(r['share'])} [{pc(r['ci95_cluster'][0])}, {pc(r['ci95_cluster'][1])}] & {len(r['hit_groups'])}/{r['groups']} & {r['loss_max']:.3f} & {'yes' if k['first_changes'] else 'no'}\\\\".replace(',','{,}',1) if r['series']>=1000 else
                 f"{lab} & {r['series']} & {r['hit']} & {pc(r['share'])} [{pc(r['ci95_cluster'][0])}, {pc(r['ci95_cluster'][1])}] & {len(r['hit_groups'])}/{r['groups']} & {r['loss_max']:.3f} & {'yes' if k['first_changes'] else 'no'}\\\\")
    T.append('\\addlinespace')
open(O+'/scale_table.tex','w').write('\n'.join(T[:-1])+'\n')
c=lambda v:'--' if v is None else '{:{f}} [{:{f}}, {:{f}}]'.format(*v[:3],f='.0f' if v[0]>=100 else '.2f')
L=[('fast_250_pr / ours_250_pr','FastVUS 250 / ours 250'),('fast_250_pr / ours_all_pr','FastVUS 250 / ours all'),('fast_2000_pr / ours_all_pr','FastVUS 2{,}000 / ours all'),('fast_all_pr / ours_all_pr','FastVUS all / ours all'),('fast_2000_both / ours_all_both','FastVUS 2{,}000 / ours all$^*$'),('orig_250_both / ours_all_both','Original 250 / ours all$^*$')]
open(O+'/bench_table.tex','w').write('\n'.join(f"{lab} & "+' & '.join(c(B['wall|'+k][t]) for t in ('t1','t2','t3'))+'\\\\' for k,lab in L)+'\n')
M={'ScalePairsB':f"{S['pairs']['B_main']:,}",'ScalePairsBall':f"{S['pairs']['B']:,}",'ScalePairsA':f"{S['pairs']['A']:,}",'ScaleSeriesA':f"{S['pairs']['series_A']:,}",'ScaleSeriesB':f"{S['pairs']['series_B']:,}"}
for tag,s in (('Eva','B_eva350'),('All','B_all'),('Ms','A_all')):
    for mt,m in (('Rf','rangeF1_100'),('Vu','vuspr_tsb_250')):
        r=S[f'{s}|{m}']; n='S'+tag+mt; k=r['rank_complete']
        M.update({n+'Hit':str(r['hit']),n+'N':f"{r['series']:,}",n+'Pct':pc(r['share']),n+'Lo':pc(r['ci95_cluster'][0]),n+'Hi':pc(r['ci95_cluster'][1]),n+'Grp':str(len(r['hit_groups'])),n+'Max':f"{r['loss_max']:.3f}",n+'Word':word(r),
          n+'GapMed':f"{r['value_gap']['p50']:.4f}",n+'GapHi':f"{r['value_gap']['p95']:.3f}",n+'FirstC':k['coarse_first'].replace('_','\\_'),n+'FirstF':k['full_first'].replace('_','\\_')})
q=B['fastvus_error']
for k,n in (('fast_250_pr','FvErrA'),('fast_2000_pr','FvErrB')):
    M.update({n+'Med':f"{q[k]['p50']:.1e}",n+'Hi':f"{q[k]['p95']:.1e}",n+'Max':f"{q[k]['max']:.1e}"})
M.update(BenchPairs=str(B['pairs']),BenchSkip=str(B['skipped']['fast_all_pr']),BenchLoad=f"{B['load_median']:.1f}",BenchLoadMax=f"{B['load_max']:.1f}",GridErrHi=f"{B['ours_250_error']['p95']:.2f}",GridErrMax=f"{B['ours_250_error']['max']:.2f}",DefGapMed=f"{B['definition_gap']['p50']:.1e}",DefGapHi=f"{B['definition_gap']['p95']:.3f}")
# exploratory split by expected grid points on anomalous positions, h = 250 * anomalous fraction
lab=lambda lo,hi:f'$h<{hi:g}$' if lo==0 else (f'$h\\ge{lo:g}$' if hi>250 else f'${lo:g}\\le h<{hi:g}$')
rows=list(zip(Q['B|vus_tsb'],Q['A|vus_tsb'])); assert all(a['h']==b['h'] for a,b in rows)
open(O+'/when_table.tex','w').write('\n'.join(f"{lab(*a['h'])} & "+' & '.join(f"{r['series']} & {r['hit']} & {pc(r['share'])} & {r['gap_p95']:.3f}" for r in (a,b))+'\\\\' for a,b in rows)+'\n')
for t,k in (('B','B|vus_tsb'),('A','A|vus_tsb')):
    M.update({f'When{t}Low':str(sum(r['hit'] for r in Q[k] if r['h'][1]<=2.5)),f'When{t}Tot':str(sum(r['hit'] for r in Q[k])),f'When{t}First':pc(Q[k][0]['share']),
      f'When{t}HighHit':str(sum(r['hit'] for r in Q[k] if r['h'][0]>=2.5)),f'When{t}HighN':f"{sum(r['series'] for r in Q[k] if r['h'][0]>=2.5):,}"})
import re
def tex(v): return '0' if v=='0.0e+00' else re.sub(r'(\d(?:\.\d)?)e([+-])0?(\d+)',lambda m:f"\\ensuremath{{{m[1]}\\cdot10^{{{'-' if m[2]=='-' else ''}{m[3]}}}}}",v).replace(',','{,}')
open(O+'/scale_numbers.tex','w').write(''.join(f'\\newcommand{{\\{k}}}{{{tex(v)}}}\n' for k,v in M.items()))
print('decision',S['DECISION_revive_rangeF1_eva350'],'faster',B['faster_in_all_terciles']); print({k:v for k,v in M.items() if k.endswith('Word')})
