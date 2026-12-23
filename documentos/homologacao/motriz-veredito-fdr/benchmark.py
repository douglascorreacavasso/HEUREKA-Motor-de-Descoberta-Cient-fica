"""Independent rational binomial reference and synthetic family simulation."""
import sys,os,json,subprocess,math,unittest,copy
from pathlib import Path
from functools import lru_cache
from fractions import Fraction
import numpy as np
D=Path(__file__).resolve().parent;r=Path(os.getenv("HEUREKA_REPO",D.parent));sys.path.insert(0,str(r))
from heureka.methods import multiplicity
from heureka.workspace import Workspace
@lru_cache(maxsize=None)
def exact(n,k,p0):
    p=Fraction(str(p0));q=1-p
    # independent rational PMF sum, no recurrence or motor reuse
    return sum((Fraction(math.comb(n,z))*p**z*q**(n-z) for z in range(k,n+1)),Fraction(0))
def reference(tests,alpha=.05):
    p=[exact(t['n'],t['k'],t['p0']) for t in tests];m=len(p);order=sorted(range(m),key=lambda i:(p[i],i))
    a=Fraction(str(alpha));passing=[j for j,i in enumerate(order,1) if p[i]<=a*j/m]
    cutoff=max(passing,default=0);selected=set(order[:cutoff])
    q=[Fraction(1)]*m
    # direct minimum over all ranks at or after i, independent sorted ascending step-up.
    for rank,idx in enumerate(order,1):q[idx]=min(Fraction(1),min(p[j]*m/k for k,j in enumerate(order,1) if k>=rank))
    nominal={i for i,t in enumerate(tests) if p[i]<=a and t['k']/t['n']>t['p0']}
    selection={i for i in selected if tests[i]['k']/tests[i]['n']>tests[i]['p0']}
    return p,q,nominal,selection
def payload(tests):
    return {'operation':'multiplicity','schema':'heureka.synthetic-binomial-family/1','synthetic':True,'assume_independent':True,'predeclared_family':True,'alpha':.05,'tests':tests}
def run_case(tests,truth):
    result=multiplicity(payload(tests));assert result['estado']=='reviewed',result
    p,q,a,b=reference(tests)
    ids=[t['id'] for t in tests];A={ids.index(id) for id in result['nominal_positive']};B={ids.index(id) for id in result['adjusted_positive']}
    assert A==a and B==b and B<=A
    assert [v['id'] for v in result['results']]==ids
    error=max(max(abs(row['p']-float(p[i])),abs(row['q_bh']-float(q[i]))) for i,row in enumerate(result['results']))
    assert error<=5.1e-7,error
    def score(s):
        fp=sum(not truth[i] for i in s);tp=len(s)-fp
        return dict(fp=fp,tp=tp,selected=len(s),fdp=fp/max(1,len(s)),power=tp/max(1,sum(truth)),false_any=bool(fp))
    return score(A),score(B),error
rows=[]
for si,seed in enumerate([2104,3811,7723,9291]):
    rng=np.random.default_rng(seed)
    for i in range(40):
        kind='all_null' if i%2==0 else 'mixed'
        truth=np.zeros(40,bool)
        if kind=='mixed':truth[rng.choice(40,10,replace=False)]=True
        tests=[]
        for j in range(40):
            p0=[.25,.5,.75][(i+j)%3];prob=p0+.18 if truth[j] else p0
            tests.append({'id':f'h{j}','n':100,'k':int(rng.binomial(100,prob)),'p0':p0})
        a,b,error=run_case(tests,truth)
        rows.append(dict(seed=seed,i=i,split='holdout' if si>=2 else 'calibration',kind=kind,A=a,B=b,reference_max_error=error))
# Edge/tie families: repeated exact p values, extremes, p0 variants; don't label scientific alternatives.
ties=[{'id':f't{i}','n':100,'k':k,'p0':.5} for i,k in enumerate([60,60,61,61,0,100,50,50])]
run_case(ties,np.zeros(len(ties),bool))
sample=payload([{'id':f'h{i}','n':100,'k':k,'p0':.5} for i,k in enumerate([51,62,75,39,50,60,65,70])])
w=Workspace(D/'synthetic-evidence.sqlite')
a=w.run(10,sample);assert a['status']=='executado' and a['result']==multiplicity(sample)
assert w.get(a['id'])['result']==a['result'];replay=w.run(12,{'id':a['id']});assert replay['result']['same_result']
# Invalid cases explicit abstention; no arbitrary input or medical/financial claims.
guards={}
def guard(name,d):guards[name]=multiplicity(d).get('reason','NOT_REJECTED')
guard('origin',dict(sample,synthetic=False));guard('dependent',dict(sample,assume_independent=False));guard('unregistered',dict(sample,predeclared_family=False))
guard('duplicate',dict(sample,tests=[sample['tests'][0]]*2));guard('count',dict(sample,tests=[dict(sample['tests'][0],k=101),sample['tests'][1]]));guard('null',dict(sample,tests=[dict(sample['tests'][0],p0=0),sample['tests'][1]]));guard('alpha',dict(sample,alpha=True));guard('ab_type',dict(sample,tests=[{'id':'a','a':[10,5],'b':[10,7]},sample['tests'][1]]));guard('size',dict(sample,tests=[]));assert all(v!='NOT_REJECTED' for v in guards.values())
# Explicit weak alternative example with insufficient evidence (not evidence of absence).
weak=payload([{'id':'weak','n':100,'k':54,'p0':.5},{'id':'null_like','n':100,'k':50,'p0':.5}])
weak_review=multiplicity(weak);assert all(x['decision']=='no_conclusion' for x in weak_review['results'])
(D/'example.json').write_text(json.dumps(sample,indent=2))
dep=str(Path(np.__file__).resolve().parent.parent)
code="""import sys,runpy
sys.path.insert(0,sys.argv.pop(1));sys.path.insert(0,sys.argv.pop(1));sys.argv=['heureka.cli',*sys.argv[1:]]
runpy.run_module('heureka.cli',run_name='__main__')
"""
proc=subprocess.run([sys.executable,'-B','-I','-c',code,str(r),dep,str(D/'example.json'),'--task','multiplicity'],capture_output=True,text=True,encoding='utf8')
assert proc.returncode==0,proc.stderr
assert json.loads(proc.stdout)==multiplicity(sample)
suite=unittest.defaultTestLoader.discover(str(r/'tests'),pattern='test_methods.py');reg=unittest.TextTestRunner(verbosity=1).run(suite)
assert reg.wasSuccessful()
h=[x for x in rows if x['split']=='holdout']
summary={}
for kind in ('all_null','mixed'):
    z=[v for v in h if v['kind']==kind]
    summary[kind]={v:{'mean_fdp':float(np.mean([x[v]['fdp'] for x in z])),'false_any_rate':float(np.mean([x[v]['false_any'] for x in z])),'power':float(np.mean([x[v]['power'] for x in z])),'sum_fp':sum(x[v]['fp'] for x in z),'sum_tp':sum(x[v]['tp'] for x in z)} for v in ('A','B')}
n=summary['all_null'];m=summary['mixed']
checks={'mixed_fdr':m['B']['mean_fdp']<=.075 and m['B']['mean_fdp']<=.6*m['A']['mean_fdp'],'null_fwer':n['B']['false_any_rate']<=.10 and n['B']['false_any_rate']<=.6*n['A']['false_any_rate'],'power':m['B']['power']>=.65 and m['A']['power']-m['B']['power']<=.20,'exact_reference':max(v['reference_max_error'] for v in rows)<=5.1e-7,'api_cli':True,'regression':reg.wasSuccessful()}
receipt={'summary':summary,'checks':checks,'rows':rows,'heldout_families':len(h),'heldout_tests':len(h)*40,'reference_max_error':max(v['reference_max_error'] for v in rows),'guards':guards,'weak_example':weak_review,'workspace_replay':True,'regression_tests':reg.testsRun,'CLI_API_parity':True,'scope':'predeclared independent synthetic binomial families, no scientific discovery'}
(D/'receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps({k:v for k,v in receipt.items() if k not in ('rows','weak_example')},indent=2))
assert all(checks.values()),checks
