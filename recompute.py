"""Offline checks from the recorded observations. Standard library, Python 3.10+."""
from pathlib import Path
import csv,json,random,math
from collections import Counter,defaultdict
def read(n):
 with open('check/'+n+'.csv',encoding='utf8') as z:return list(csv.DictReader(z))
def interval(N,n,k):
 # Integer arithmetic. Invert two equal-tailed 2.5% tests (sampling without replacement).
 denom=math.comb(N,n)
 def cdf(K,j):
  return sum(math.comb(K,i)*math.comb(N-K,n-i) for i in range(j+1))
 def first(pred):
  lo,hi=0,N
  while lo<hi:
   mid=(lo+hi)//2
   if pred(mid):hi=mid
   else:lo=mid+1
  return lo
 return first(lambda K:40*(denom-cdf(K,k-1))>=denom),first(lambda K:40*cdf(K,k)<denom)-1
def survey():
 x=read('sample');s=sorted(r['task'] for r in x);random.Random(202612270523).shuffle(s)
 assert len(x)==len(set(s))==21272 and s==[r['task'] for r in x]
 q=[r['task'] for r in x if int(r['eligible'])];assert len(q)==12991
 d=read('audit');assert [r['task'] for r in d]==q[:1000]
 assert Counter(r['case'] for r in d)==dict(within=981,audit=17,open=1,unmatched=1)
 qual={r['task'] for r in d if r['case']=='audit'}
 v=read('evidence');assert len(v)==90
 st={}
 for r in read('class'):
  u=r['task'];assert r['base_match']==r['count_ok']==r['merged']=='1'
  sub=[p for p in v if p['task']==u]
  def match(a,b):
   return all(any(p['role']==role and (p['head_match'],p['merge_match'])==(a,b) for p in sub) for role in ['prod','test'])
  y='confirmed' if match('change','base') else 'opposite' if match('base','change') else 'other'
  assert y==r['case'];st[u]=y
 assert set(st)==qual and Counter(st.values())==dict(confirmed=4,other=8,opposite=5)
 assert len(set(s[:300])&set(q))==191 and len(set(s[:300])&qual)==2
 assert not any(st.get(u)=='confirmed' for u in s[:300])
 print('Direct survey. Uniform 300 from 21272, eligible 191, inspected 2, confirmed 0. Exact 95% interval (counts)',interval(len(x),300,0))
 print('Uniform conditional sample. Eligible 12991, sampled 1000, reviewed 17, 90 outside paths.',dict(Counter(st.values())))
 hits={u for u in st if st[u]=='confirmed'}
 assert hits&{r['task'] for r in read('survivors')}=={'graph-gophers__graphql-go-356'}
 print('Head-side matches',sorted(hits))
 for k in (3,4,5):
  l,h=interval(len(q),1000,k)
  print('Hits',k,'scaled estimate %.4f%%; exact 95%% interval [%d,%d] or [%.4f,%.4f]%%'%(100*len(q)*k/1000/len(x),l,h,100*l/len(x),100*h/len(x)))
 assert interval(len(q),1000,4)==(16,129) and interval(len(q),1000,5)==(23,147)
 assert interval(len(x),300,0)==(0,258)
def paths():
 a=read('projections');assert len(a)==106 and len({r['task'] for r in a})==106
 p=read('paths');assert len(p)==396
 for r in a:
  q=[w for w in p if w['task']==r['task']]
  assert bool(int(r['anchor']))==all(int(w['ids']) for w in q)
  assert bool(int(r['pr_shared']))==any(int(w['overlap']) for w in q)
  assert not json.loads(r['missing'])
 def result(v):return sum(x['kept']=='exact' for x in v),sum(x['upstream']=='exact' for x in v)
 assert result(a)==(87,97) and not any(r['kept']=='exact' and r['upstream']!='exact' for r in a)
 assert Counter(r['kept'] for r in a)==dict(exact=87,mismatch=18,straddle=1)
 assert Counter(r['upstream'] for r in a)==dict(exact=97,mismatch=5,rejected=4)
 for k in ['pr_shared','strict','anchor','source_count']:
  for b in '10':
   t=[x for x in a if x[k]==b]
   print(k,b,len(t),'exact from scoped task and upstream diff',result(t))
def trials():
 a=[json.loads(x) for x in open('check/reports.jsonl',encoding='utf8')];assert len(a)==200
 p={}
 for r in a:
  key=(r['task'],r['program'],r['policy']);assert r['reward']==int(all((r['Fmap']|r['Kmap']).values()))
  p.setdefault(key,[]).append(r)
 assert len(p)==100
 for k,items in p.items():
  assert {r['rep'] for r in items}=={0,1} and all(items[0][f]==items[1][f] for f in ['Fmap','Kmap','prior','reward','explicit'])
 t=read('traced');assert len(t)==16 and all(int(x['ok']) for x in t)
 assert sum(int(r['unique']) for r in read('counts'))==14
 assert Counter(r['samebytes'] for r in read('workflows'))=={'1':3,'absent':1}
 assert all(r['test_patch']==r['cmd']==r['patch']==r['base_commit']==r['PASS_TO_PASS']==r['FAIL_TO_PASS']=='1' for r in read('catalog') if r['table']=='catalog')
 for r in t:
  u=r['task'];prog='A'+r['trace'].split('-')[-1]
  def g(k,m=prog):return p[(u,m,k)][0]
  assert g('origin')['reward']==int(not u.startswith('openmdao'))
  if u.startswith(('pyomo','stac')):
   assert g('release')['reward']==g('scoped')['reward']==g('release',prog+'x')['reward']==1
   m=g('scoped',prog+'x')
   assert m['reward']==0 and m['explicit']==1 and m['Fp']==m['F'] and m['Kp']==m['K']-1
   missed=[k for k,v in m['Kmap'].items() if not v]
   assert len(missed)==1 and missed[0].endswith(('::test_named_expr','::test_supplying_href_in_init_does_not_fail'))
  else:
   assert g('extra',prog+'x')['reward']==1
   if u.startswith('jlowin'):
    assert g('inside')['prior']=='pass' and g('inside',prog+'x')['prior']=='fail'
    assert g('inside')['reward']==g('inside',prog+'x')['reward']==1
    for lab in ['B','R',prog]:assert g('earlier',lab)['prior']=='pass'
    for lab in ['X','D',prog+'x']:assert g('earlier',lab)['prior']=='fail'
   else:
    assert g('origin')['explicit']==1 and g('extra','X')['reward']==1
    assert g('origin')['Fmap']==g('origin','B')['Fmap']
 cnt={u['task']:int(u['unique']) for u in read('counts')}
 assert len(cnt)==4 and all(len([y for y in t if y['task']==u])==4 for u in cnt)
 groups=read('patch-groups')
 assert len(groups)==16 and {(r['task'],r['trace']) for r in groups}=={(r['task'],r['trace']) for r in t}
 for u,n in cnt.items():
  assert len({r['within_task_group'] for r in groups if r['task']==u})==n
 assert sum(n for u,n in cnt.items() if u.startswith(('pyomo','stac')))==6
 assert len({x['task'] for x in read('catalog') if x['table']=='catalog' and x['problem_statement']=='1'})==4
 # confirmed differential
 print('Trace reconstructions 16 in 4 tasks, 14 distinct diffs. Matching local V2 credits 12/16. Two V2.1 tasks, 8/8 unmodified pass both policies. With reversals 8/8 vs 0/8. FastMCP 4/4 vs 0/4 with earlier check. OpenMDAO 0/4 vs 4/4 when outside edits added.')
 print('200 runs in 100 cells, all repeated decisions matched. Cumulative elapsed seconds',round(sum(r['seconds'] for r in a),2))
if __name__=='__main__':survey();paths();trials()
