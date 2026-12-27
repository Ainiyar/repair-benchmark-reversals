"""Reconcile the file comparison with the scoring comparison using existing observations."""
import json,csv,io
from pathlib import Path
from collections import defaultdict,Counter

def read(name):
    return list(csv.DictReader(io.StringIO(load(name))))
def outcome(e):
    if 'events' in e:
        by_name=defaultdict(list)
        for node,phase,verdict,_ in e['events']:
            by_name[node].append((phase,verdict))
        happy=[('setup','passed'),('call','passed'),('teardown','passed')]
        return {k:'F' if any(x=='failed' for _,x in v) else 'P' if v==happy else '?' for k,v in by_name.items()}
    return {k:'F' if 'F' in v else 'P' if set(v)=={'P'} else '?' for k,v in e['obs'].items()}
def run():
    histories=read('legacy/check/survivors.csv')
    cases=sorted(r['task'] for r in histories if r['local']=='1')
    assert len(histories)==13 and len(cases)==7
    assert set((r['task'],r['language'],r['local']) for r in histories)==set((r['task'],r['language'],r['local']) for r in read('replay-scope.csv'))
    print('V2.1 executed and unexecuted',[(s,dict(Counter(r['language'] for r in histories if r['local']==s))) for s in ('1','0')])
    tracked=read('legacy/check/tracked.csv')
    executed={z['task'] for z in read('legacy/check/ablation.csv')}
    by_file=[z for z in read('legacy/check/within-task.csv') if z['task'] in executed]
    for role in ['prod','test']:
        diff=[(r['task'],r['file']) for r in by_file if r['field']==role and (r['same'] if r['owned']=='1' else r['up_base'])=='0']
        print('Different paths between scoped and upstream',role,diff)
        if role=='prod':assert len(set(x[0] for x in diff))==2 and len(set(x['task'] for x in by_file))==11
    pr={r['task']:r for r in read('check/projections.csv')}
    overlay=read('legacy/check/merge-overlay.csv')
    source=read('check/paths-check.csv')
    rebuild=read('legacy/check/rebuild.csv')
    failures=read('legacy/check/rebuild-differences.csv')
    results=[];items=[];counts=Counter()
    for u in cases:
        assert any(t['task']==u and t['same_witness']==t['base_same']=='1' for t in tracked)
        if u in pr:
            assert pr[u]['upstream']=='exact'
            t={r['path']:r for r in overlay if r['task']==u and r['claimed']=='1'}
            p={r['file']:r for r in source if r['task']==u}
            assert t.keys()==p.keys() and len(p)>0
            assert all(t[f]['url']==p[f]['after_url'] and t[f]['base'] in p[f]['before_url'] for f in t)
            assert all(r['up_base']=='1' for r in by_file if r['task']==u and r['owned']=='0')
            counts['tasks']+=1;counts['pr_paths']+=len(t)
        else:assert u=='python-babel__babel-338'
        row={'task':u,'merged_paths_checked':len(t) if u in pr else 'PR diff fallback'}
        flags=[];rs=[]
        for plan,reference in [('trim','trim'),('upstream','upstream')]:
            def outcomes(program):
                trials=[]
                for rep in [0,1]:
                    path='records/'+u+'/'+program+'-'+plan+'-'+str(rep)+'.json'
                    record=json.loads(load(path))
                    assert record['meta']['task']==u and record['meta']['rep']==rep
                    trials.append(outcome(record))
                    counts['original_execution_records']+=1
                assert trials[0]==trials[1],(u,plan,program)
                return trials[0]
            B=outcomes('start');ref=outcomes(reference)
            D=outcomes('stock');U=ref if reference=='upstream' else outcomes('upstream')
            names={n:('F' if B[n]=='F' else 'K') for n,s in ref.items() if s=='P' and B.get(n) in {'P','F'}}
            assert all(U.get(n)=='P' for n in names)
            diff={(n,role,D.get(n,'-')) for n,role in names.items() if D.get(n)!='P'}
            saved={(r['item'],r['role'],r['status']) for r in failures if r['task']==u and r['candidate']=='D' and r['tests']==plan}
            assert diff==saved and diff and all(role=='K' for _,role,_ in diff)
            cnt=Counter(names.values())
            nf=sum(v=='F' for _,_,v in diff)
            assert nf>0
            original=[r for r in rebuild if r['task']==u and r['tests']==plan]
            assert len(original)==2
            for r in original:
                assert (int(r['newF']),int(r['newK']),int(r['D_fail']),int(r['D_pass']))==(cnt['F'],cnt['K'],nf,len(names)-len(diff))
                assert r['U_result']=='1' and r['D_result']=='0'
            flags.append(diff);rs.append(names)
            row[plan+'_F']=cnt['F'];row[plan+'_K']=cnt['K']
        assert flags[0]==flags[1]
        row['explicit_preservation_failure_names']=nf
        row['remaining_uncredited_names']=len(diff)-nf
        row['same_dictionary_of_roles']=int(rs[0]==rs[1])
        for n,role,status in sorted(diff):
            items.append(dict(task=u,name=n,role=role,status_both=status))
        print(u,'F/K',row['trim_F'],row['trim_K'],'versus',row['upstream_F'],row['upstream_K'],'same failures',nf,'other nonpasses',len(diff)-nf)
        results.append(row)
    print(dict(counts),'Identical missing-credit records',len(items),'explicit failures',sum(x['status_both']=='F' for x in items))
    print('Tasks with identical name-to-role maps',sum(x['same_dictionary_of_roles'] for x in results))
    assert counts==Counter(tasks=6,pr_paths=18,original_execution_records=98)
    assert len(items)==74 and sum(x['status_both']=='F' for x in items)==28
    assert sum(x['same_dictionary_of_roles'] for x in results)==2
    for key,data in [('scoring-linkage',results),('affected-names',items)]:
        output=io.StringIO()
        out=csv.DictWriter(output,fieldnames=data[0],lineterminator='\n')
        out.writeheader();out.writerows(data)
        assert output.getvalue()==Path(key+'.csv').read_text(encoding='utf8')

def load(f):
    return Path(f).read_text(encoding='utf8')

if __name__=='__main__':
    run()
