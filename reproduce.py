"""Run the offline analyses from a clean extraction. No network or package install."""
import csv,sys,subprocess,json,statistics
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parent
def read(path):
    with (ROOT/path).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def summary():
    prefix='legacy/check/'
    d=[r for r in read(prefix+'branches.csv') if r['release']=='v2' and r['supported']=='1']
    n={r['task'] for r in d}
    repos={r['repo'].lower() for r in d}
    langs={r['language'] for r in d}
    assert (len(d),len(n),len(repos),len(langs))==(121,106,63,9)
    targets=read('figures/data/targets.csv')
    assert {r['task'] for r in targets}==n
    runtime=[float(r['seconds']) for r in read(prefix+'cost-screen.csv') if r['release']=='v2']
    print('\nSELECTED RESULTS')
    print('V2: %d pairs, %d target tasks, %d repositories, %d languages.'%(len(d),len(n),len(repos),len(langs)))
    print('Cached scan median %.2f s.'%statistics.median(runtime))
    a=read(prefix+'ablation.csv')
    assert a==read('figures/data/ablation.csv')
    rows=[r for r in a if r['rep']=='0' and r['release']=='update']
    for suite,rule in [('stock','release'),('stock','rerun'),('trim','release'),('trim','rerun')]:
        labels={'11':'both','01':'upstream only','10':'distributed only','00':'neither'}
        pairs=[r for r in rows if r['tests']==suite and r['policy']==rule]
        assert len(pairs)==7
        print('V2.1 tests = %-5s, list = %-7s '%(suite,rule),dict(Counter(labels[r['stock']+r['upstream']] for r in pairs)))
    l=read('scoring-linkage.csv')
    print('Reconstruction sensitivity: %s/7 role maps changed, %s explicit failures, %s other missing credits.'%(
      sum(x['same_dictionary_of_roles']=='0' for x in l),
      sum(int(x['explicit_preservation_failure_names']) for x in l),
      sum(int(x['remaining_uncredited_names']) for x in l)))
    print('Agent comparisons by task (trajectory counts for the first pass).')
    reports=[json.loads(x) for x in (ROOT/'check/reports.jsonl').read_text(encoding='utf8').splitlines()]
    for task in ['pyomo__pyomo-2849','stac-utils__pystac-208']:
        vals=[]
        for paired in [False,True]:
            for policy in ['release','scoped']:
                cells=[x['reward'] for x in reports if x['task']==task and x['policy']==policy and x['program'].startswith('A') and x['program'].endswith('x')==paired and x['rep']==0]
                assert len(cells)==4
                vals.append(sum(cells))
        assert vals==[4,4,4,0]
        print(task,'as reconstructed (published/rebuilt)',vals[:2],'with the historical reversal',vals[2:])
    print('Completed. These are analyses of recorded observations, with no new project executions.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Please run Python without optimization.')
    for f in ['legacy/verify.py','legacy/checkmore.py','recompute.py','linkage.py']:
        path=ROOT/f
        print('\n--- '+f+' ---',flush=True)
        subprocess.run([sys.executable,'-B','-X','utf8',path.name],cwd=path.parent,check=True)
    summary()
