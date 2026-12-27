"""Build candidate requirements from two repeated test runs at each of two endpoints.
Only stable explicit results count. The candidate submitted for evaluation is not an input.
Files contain JSON objects mapping full native test names to P, F or ?.
"""
import argparse,json
def build(b1,b2,r1,r2):
 a=sorted(set.union(*(set(x) for x in [b1,b2,r1,r2])))
 F=[];K=[];open_names=[]
 for t in a:
  if r1.get(t)==r2.get(t)=='P' and b1.get(t)==b2.get(t) and b1.get(t) in ['P','F']:
   (F if b1[t]=='F' else K).append(t)
  else:open_names.append(t)
 return dict(FAIL_TO_PASS=F,PASS_TO_PASS=K,needs_review=open_names,has_recovery=bool(F))
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('files',nargs=4,help='Base run 1 and 2, then scoped implementation runs 1 and 2')
 print(json.dumps(build(*[json.load(open(fn,encoding='utf-8')) for fn in ap.parse_args().files]),indent=1))
