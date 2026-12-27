"""Summarize the compact evidence, without third-party libraries. Run from the legacy directory."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,sys
def read(t):
 with open(Path('check',t+'.csv'),encoding='utf-8') as f:return list(csv.DictReader(f))
def group(rows):return [len(rows)]+[len({r[k].lower() for r in rows}) for k in ['task','repo','language']]
def source():
 census=read('census')
 for a in census:
  k=a['version'];b=next(z for z in read('independent-counts') if z['release']==k)
  assert [a[t] for t in ['n','with_ids','pairs','bothpaths','both']]==[b[t] for t in ['tasks','eligible','pairs','overlap','both']]
  alerts={tuple(sorted((r['task'],r['partner']))) for r in read('pairdirs') if r['release']==k}
  assert alerts=={tuple(sorted((r['left'],r['right']))) for r in read('matches-'+k)}
  print('Census',k,'records / comparable / pairs / overlap / inverse pairs',a['n'],a['with_ids'],a['pairs'],a['bothpaths'],len(alerts))
 v=[r for r in read('branches') if r['release']=='v2']
 z=[r for r in v if r['supported']=='1']
 for t in v:
  assert (t['supported']=='1')==((t['samebase'],t['linear'],t['prod_head'],t['test_head'],t['prod_merge'],t['test_merge'])==('1','1','patch','patch','base','base'))
  assert t['prior']<t['landing']
 assert all(r['outcome']=='byte' for r in read('byte-files') if r['release']=='v2')
 assert len(v)*2==len([r for r in read('byte-files') if r['release']=='v2'])
 print('V2 pairs/tasks/repos/languages',group(v),group(z))
 for q,flag in [('seen','0'),('complete','1'),('strict','1'),('code','1'),('base_merge','1'),('F','1')]:
  print(q,flag,group([r for r in z if r[q]==flag]))
 a={r['task']:r for r in z}
 print('By language',Counter(r['language'] for r in a.values()))
 print('Repos grouped by task count',Counter(Counter(r['repo'].lower() for r in a.values()).values()))
 rows=read('survivors')
 print('Carry-over: three-snapshot / paired-in-new',Counter((r['branch'],r['paired']) for r in rows))
 print('Leaderboard',Counter(r['state'] for r in read('one-side')),Counter((r['method'],r['revert'],r['forward'])for r in read('one-summary')))
 print('Full block endpoints on PR signed lines',Counter(r['signed'] for r in read('fullcontrol')))
def score():
 a=read('ablation');t=read('regrade');r=read('rebuild')
 def bits(row):return ''.join(row[n] for n in ['start','stock','trim','upstream'])
 runs=read('run-summary')+read('rule-runs')
 assert len(set((r['task'],r['cell'],r['rep']) for r in runs))==len(runs)
 print('Recorded invocations, before adding the component analysis',len(runs),'seconds',round(sum(float(r['seconds']) for r in runs),2))
 u0=set()
 for tab in [a,t,r]:
  assert len(tab)==2*len([x for x in tab if x['rep']=='0'])
  assert all(dict(x,rep='1') in tab for x in tab if x['rep']=='0')
 for k in ['update','v2']:
  z=[x for x in a if x['rep']=='0' and x['release']==k]
  for mode in ['stock','trim']:
   for rule in ['release','rerun']:
    b=[x for x in z if x['policy']==rule and x['tests']==mode]
    print(k,mode,rule,Counter(bits(x) if int(x['F']) else 'no_F' for x in b))
  if k=='update':u0={x['task'] for x in z}
  for h in z:
   if h['tests']=='trim' and h['policy']=='rerun' and int(h['F']):
    assert bits(h)=='0011' and h['stock_Ft']==h['F'] and int(h['stock_fail'])>=1
 print('V2.1 transitions',Counter((x['published'],x['rebuilt']) for x in read('requirements') if x['task'] in u0))
 for x in r:
  if x['rep']=='1' or x['release']!='update' or x['tests']!='restore':continue
  print(x['task'],'restore/incl. earlier IDs (BDRU)',''.join(x[k+'_orig'] for k in 'BDRU'),''.join(x[k+'_plus'] for k in 'BDRU'))

if __name__=='__main__':source();score()
