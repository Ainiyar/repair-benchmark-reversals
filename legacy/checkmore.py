"""Rebuild and check quantitative statements from fine-grained outcome records."""
import json,csv
from collections import Counter
from pathlib import Path as P
from verify import read
from rebuild import build
rows=read('ablation')
parts=read('parts')
tgt=read('component-names')
D=read('factories')
for s in (rows,parts,tgt,D):
 k='repeat' if s==D else 'rep'
 def norm(x):return tuple((a,b) for a,b in x.items() if a not in (k,'seconds'))
 assert Counter(norm(z) for z in s if z[k]=='0')==Counter(norm(z) for z in s if z[k]=='1')
p=read('run-summary')+read('rule-runs')+parts
print('All timed invocations',len(p),'total child elapsed seconds',round(sum(float(t['seconds']) for t in p),2))
assert len(p)==396
print('Factory calls, dimension probes and scores')
for r in D[:4]:
 assert (int(r['credit'])==int(r['earlier_code_removed'])) and (int(r['required'])==5+12*int(r['earlier_code_removed']))
 assert (r['array']=='DataArray' and r['dataset']=='Dataset')==bool(int(r['factory_fix']))
 assert ('ValueError' in r['dimensions'])==bool(int(r['earlier_code_removed']))
 print(r['factory_fix'],r['earlier_code_removed'],r['required'],r['credit'])
for s in ['released','scoped']:
 a=[x for x in tgt if x['rep']=='0' and x['tests']==s];print('component',s,Counter(x['pattern'] for x in a))
ledger=read('requirements')
print('Independently reconstruct scoped lists from per-name records')
for d in sorted(P('events').iterdir()):
 def fetch(cell,r):return json.loads((d/(cell+str(r)+'.json')).read_text(encoding='utf-8'))
 for c in ['start','trim','stock','upstream']:assert fetch(c,0)==fetch(c,1)
 y=build(fetch('start',0),fetch('start',1),fetch('trim',0),fetch('trim',1))
 assert y==json.loads((d/'candidate.json').read_text(encoding='utf-8'))
 R=set(y['FAIL_TO_PASS']);K=set(y['PASS_TO_PASS'])
 for names,side in [(R,'F'),(K,'K')]:assert names=={v['name'] for v in ledger if v['task']==d.name and v['rebuilt']==side}
 q=next(t for t in rows if t['task']==d.name and t['tests']=='trim' and t['policy']=='rerun' and t['rep']=='0')
 assert len(R)==int(q['F']) and len(K)==int(q['K'])
 a=fetch('stock',0);b=fetch('upstream',0)
 counts=Counter(a.get(h,'?') for h in K)
 assert all(b.get(h)=='P' for h in R|K)
 assert all(a.get(h)=='P' for h in R)
 assert counts['P']==int(q['stock_Kt']) and counts['F']==int(q['stock_fail'])
 print(d.name,len(R),len(K),counts['P'],counts['F'],counts['?'])
for k in ['board','v2','update']:
 A={tuple(sorted((a['task'],a['partner']))) for a in map(json.loads,open('check/detect-'+k+'.jsonl',encoding='utf-8'))}
 B={tuple(sorted((a['left'],a['right']))) for a in read('matches-'+k)}
 assert A==B
 print('pair set',k,len(A))
print('Recorded comparisons verified.')

h=read('shell');sides=[json.loads(z) for z in open('check/shell-reports.jsonl',encoding='utf8')]
assert len(h)==len(sides)==56
assert len({(r['task'],r['program'],r['tests'],r['rep']) for r in h})==56
assert all(all(int(x[k]) for k in ['outcomes','listed','verdict','code']) for x in h)
count=0
for x in sides:
 for tag in ['fail_to_pass','pass_to_pass']:
  assert x['report'][tag]==x['expected'][tag]
  count+=len(x['expected'][tag])
 assert x['report']['resolved']==x['expected']['resolved']
assert count==9012
print('Release scripts in the local environments:',len(h),'runs,',count,'individual name decisions incl. repetitions. All matched.')
