"""Locate file pairs with opposite edits in the production and test portions of two tasks.
Inputs are SWE-rebench style JSON Lines (stdlib) or Parquet (duckdb). No Git checkout.
Use the earlier release as --catalog to search across corpora. Each output is a lead.
"""
import argparse,collections,json,re,sys
def records(path):
 if path.endswith(('.parquet','.pq')):
  import duckdb
  db=duckdb.connect(config={'threads':1})
  cur=db.execute('select repo,instance_id,patch,test_patch from read_parquet(?)',[path])
  while (batch:=cur.fetchmany(300)):
   yield from batch
 else:
  with open(path,encoding='utf-8') as f:
   for line in f:
    a=json.loads(line)
    yield a['repo'],a['instance_id'],a['patch'],a['test_patch']
def edits(text):
 for path,a,b in re.findall(r'^diff --git a/(.*?) b/\1\nindex ([0-9a-f]{7,})\.\.([0-9a-f]{7,})(?: |\n)',text or '',re.M):
  if a!=b and a.strip('0') and b.strip('0'):yield path,a,b
def compatible(a,b):
 return a.startswith(b) or b.startswith(a)
def detect(source,catalog=None):
 idx=collections.defaultdict(list);stats=collections.Counter()
 def pass_over(q,query,insert):
  for repo,u,p,t in records(q):
   repo=repo.lower().strip();u=u.lower().strip()
   lists=[list(edits(s)) for s in (p,t)]
   stats['rows' if query else 'catalog_rows']+=1
   if not all(lists):continue
   if query:
    stats['eligible']+=1;candidates={}
    for role,items in enumerate(lists):
     for path,a,b in items:
      for v,pre,post in idx.get((repo,role,path,b[:7],a[:7]),()):
       if v!=u and compatible(b,pre) and compatible(a,post):
        candidates.setdefault(v,[set(),set()])[role].add(path)
    for v,(pp,tt) in sorted(candidates.items()):
     if pp and tt:
      stats['alerts']+=1
      yield dict(repo=repo,task=u,partner=v,production=sorted(pp),tests=sorted(tt))
   if insert:
    for role,items in enumerate(lists):
     for path,a,b in items:idx[repo,role,path,a[:7],b[:7]].append((u,a,b))
 if catalog:yield from pass_over(catalog,False,True)
 yield from pass_over(source,True,not catalog)
 print(dict(stats),file=sys.stderr)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('source');ap.add_argument('--catalog')
 opts=ap.parse_args()
 for hit in detect(opts.source,opts.catalog):print(json.dumps(hit))
