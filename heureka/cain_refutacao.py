"""Offline numerical CAIN hypothesis proposals, scoped to declared civil/synthetic data."""
import hashlib,json,sqlite3,subprocess
from contextlib import closing
from pathlib import Path
import numpy as np
from .engines import vector
ENGINE=Path(__file__).resolve().parent/'cain24'
DOMAIN='heureka-cain-refutacao'
BASES={'quadratic':lambda t:t*t,'cubic':lambda t:t*t*t,'absolute':np.abs,'sine':np.sin,'tanh':np.tanh}

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def profile_path(path):
    p=Path(path)
    return p.with_name(p.stem+'.cain24.sqlite')
def db_open(path):
    d=sqlite3.connect(path,timeout=5)
    try:
        d.execute('CREATE TABLE IF NOT EXISTS receipts(id TEXT PRIMARY KEY,plan TEXT NOT NULL,success INTEGER NOT NULL)')
        d.execute('CREATE TABLE IF NOT EXISTS graph(id INTEGER PRIMARY KEY CHECK(id=1),state TEXT NOT NULL)')
        d.execute('CREATE TABLE IF NOT EXISTS holdouts(content TEXT PRIMARY KEY,source TEXT UNIQUE,dataset TEXT NOT NULL,report TEXT NOT NULL)')
        return d
    except Exception:
        d.close();raise
def vendor():
    for name,sha in json.loads((ENGINE/'MANIFEST.json').read_text('utf-8')).items():
        if hashlib.sha256((ENGINE/name).read_bytes()).hexdigest()!=sha:raise ValueError('CAIN integrity')
def plan_candidates(db_path):
    vendor()
    votes={}
    if Path(db_path).is_file():
        with closing(db_open(db_path)) as db:
            row=db.execute('SELECT state FROM graph WHERE id=1').fetchone()
            if row:
                for e in json.loads(row[0])['arestas']:votes[e['acao']]=votes.get(e['acao'],0)+e['acertos']-e['erros']
    keys=sorted(BASES,key=lambda x:(-votes.get(x,0),x));acts=[]
    for i,a in enumerate(keys,1):
        acts.append(dict(id=a,role=a,requires=[[0,0,0]],delta=[],assign=[[0,i]]))
        for j,b in enumerate(keys,1):
            if j>i:
                acts.append(dict(id='then-'+a+'-'+b,role=b,requires=[[0,i,i],[1,0,0]],delta=[],assign=[[1,j]]))
    q=dict(version=3,goal='plan',id='refutation',context=dict(domain=DOMAIN,initial=[0,0],limits=[len(keys),len(keys)],target=[[0,1,len(keys)],[1,1,len(keys)]],actions=acts,horizon=2),constraints=dict(budget=300,alternatives=8))
    r=subprocess.run(['node',str(ENGINE/'bridge-r24.cjs')],input=json.dumps(dict(action='request',request=q,memory={})),encoding='utf-8',capture_output=True,check=True,timeout=12)
    r=json.loads(r.stdout)
    if not r.get('ok'):raise ValueError('CAIN refused')
    r=r['result']
    if r.get('version')!=3 or r.get('id')!='refutation' or r.get('used',301)>300:raise ValueError('invalid plan')
    plans=[]
    for a in r.get('alternatives',[]):
        path=a['path']
        if len(path)!=2 or path[0] not in BASES or not path[1].startswith('then-'+path[0]+'-'):raise ValueError('invalid path')
        b=path[1][len('then-'+path[0]+'-'):]
        if b not in BASES or b==path[0]:raise ValueError('invalid composition')
        pair=sorted([path[0],b])
        if pair not in plans:plans.append(pair)
    return plans
def predict(x,y,test,path):
    if len(set(path))!=2 or any(x not in BASES for x in path):raise ValueError('invalid basis path')
    lo,hi=float(x.min()),float(x.max())
    if hi<=lo:raise ValueError('constant input')
    center=lo/2+hi/2;scale=hi/2-lo/2
    def design(v):
        t=(v-center)/scale
        return np.column_stack([np.ones(len(v)),t,BASES[path[0]](t),BASES[path[1]](t)])
    a=design(x);b=design(test)
    if not np.isfinite(a).all() or not np.isfinite(b).all() or np.linalg.matrix_rank(a)!=a.shape[1] or np.linalg.cond(a)>1e9:raise ValueError('ill-conditioned candidate')
    pred=b@np.linalg.lstsq(a,y,rcond=None)[0]
    if not np.isfinite(pred).all():raise ValueError('nonfinite prediction')
    return pred
def rmse(y,p):
    r=float(np.sqrt(np.mean((y-p)**2)))
    if not np.isfinite(r):raise ValueError('nonfinite residual')
    return r
def explore(d,base,db_path,replay=None):
    if d.get('cain_scope') not in ('civil_numeric','synthetic') or base['count']==0:return base
    report={'engine':'CAIN R24 symbolic','status':'hypotheses_only','plans':[],'baseline_preserved':True,'selected':None,'prospective':None,
        'limitation':'Propostas numericas exploratorias. Evidencia prospectiva somente declarada independente, sem causalidade, novidade universal ou treino neural.'}
    result={**base,'cain':report}
    if replay is not None and replay.get('status') in ('engine_unavailable','prospective_reused'):
        return {**base,'cain':replay}
    try:
        pro=d.get('cain_prospective')
        holdout=None
        if isinstance(pro,dict) and isinstance(pro.get('source_id'),str) and pro['source_id'] and pro.get('independent') is True:
            # Hash only for reuse protection; never pass these values into candidate generation/fitting.
            px,py=vector(pro['x'],'prospective_x',12),vector(pro['y'],'prospective_y',12)
            if len(px)==len(py):
                holdout={'content':digest(sorted(zip(px.tolist(),py.tolist()))),'source':digest(pro['source_id']),'dataset':digest(d)}
                if replay is None and Path(db_path).is_file():
                    with closing(db_open(db_path)) as db:
                        old=db.execute('SELECT dataset,report FROM holdouts WHERE content=? OR source=?',(holdout['content'],holdout['source'])).fetchone()
                    if old:
                        if old[0]==holdout['dataset']:return {**base,'cain':json.loads(old[1])}
                        report['status']='prospective_reused';return result
        plans=replay['plans'] if replay is not None else plan_candidates(db_path)
        x,y=vector(d['x'],'x',12),vector(d['y'],'y',12)
        if len(x)!=len(y) or len(x)>10000:raise ValueError('bounded numeric sample required')
        n=len(x)*3//4;fit_n=n*2//3
        report['plans']=plans
        report['split']={'train_selection_n':fit_n,'validation_selection_n':n-fit_n,'baseline_test_n':len(x)-n,'selection_metric':'rmse_on_internal_validation','baseline_test_used_for_selection':False}
        if fit_n<12 or n-fit_n<6:
            report['status']='insufficient_development';return result
        scores=[]
        for p in plans:
            try:scores.append((rmse(y[fit_n:n],predict(x[:fit_n],y[:fit_n],x[fit_n:n],p)),tuple(p)))
            except (ValueError,np.linalg.LinAlgError):continue
        if not scores:report['status']='no_valid_candidate';return result
        score,path=min(scores,key=lambda v:(v[0],v[1]))
        report['selected']={'path':list(path),'validation_rmse':score}
        pro=d.get('cain_prospective')
        if pro is None:return result
        # Only one already-selected model evaluated on prospective data, never used to select.
        if not isinstance(pro,dict) or pro.get('independent') is not True or not isinstance(pro.get('source_id'),str) or not isinstance(d.get('source_id'),str) or not pro['source_id'] or not d['source_id'] or pro['source_id']==d['source_id']:
            report['status']='prospective_rejected';return result
        xx,yy=vector(pro['x'],'prospective_x',12),vector(pro['y'],'prospective_y',12)
        if len(xx)!=len(yy) or len(xx)>10000 or np.any(xx<x[:n].min()) or np.any(xx>x[:n].max()) or set(zip(xx.tolist(),yy.tolist()))&set(zip(x.tolist(),y.tolist())):
            report['status']='prospective_rejected';return result
        a=np.column_stack([np.ones(n),x[:n]])
        old=np.column_stack([np.ones(len(xx)),xx])@np.linalg.lstsq(a,y[:n],rcond=None)[0]
        new=predict(x[:n],y[:n],xx,list(path))
        old_err,new_err=rmse(yy,old),rmse(yy,new)
        old_bad,new_bad=int(np.count_nonzero(np.abs(yy-old)>base['tolerance'])),int(np.count_nonzero(np.abs(yy-new)>base['tolerance']))
        success=bool(new_bad==0 and old_bad>0 and new_err<old_err)
        report['prospective']={'holdout_guard':holdout,'n':len(xx),'baseline_rmse':old_err,'candidate_rmse':new_err,'baseline_counterexamples':old_bad,'candidate_counterexamples':new_bad,'passed':success,'source_independence_declared':True,'evaluated_models':1}
        report['status']='prospective_tolerance_met' if success else 'prospective_not_met'
        report['receipt']=digest({'data':digest(d),'path':list(path),'result':report['prospective']})
    except (ValueError,KeyError,TypeError,OSError,sqlite3.Error,subprocess.SubprocessError,np.linalg.LinAlgError):
        report={'engine':'CAIN R24 symbolic','status':'engine_unavailable','plans':[],'baseline_preserved':True,'selected':None,'prospective':None,'limitation':'CAIN indisponivel ou contrato numerico rejeitado; baseline preservado.'}
        result={**base,'cain':report}
    return result
def record(db_path,result):
    c=result.get('cain',{})
    p=c.get('prospective')
    if not p or c.get('status') not in ('prospective_tolerance_met','prospective_not_met'):return
    vendor()
    with closing(db_open(db_path)) as db,db:
        guard=p['holdout_guard']
        old=db.execute('SELECT dataset FROM holdouts WHERE content=? OR source=?',(guard['content'],guard['source'])).fetchone()
        if old and old[0]!=guard['dataset']:raise ValueError('Prospective data already used')
        db.execute('INSERT OR IGNORE INTO holdouts VALUES (?,?,?,?)',(guard['content'],guard['source'],guard['dataset'],json.dumps(c)))
        changed=db.execute('INSERT OR IGNORE INTO receipts VALUES (?,?,?)',(c['receipt'],json.dumps(c['selected']['path']),int(p['passed']))).rowcount
        if not changed and db.execute('SELECT 1 FROM graph WHERE id=1').fetchone():return
        events=[dict(id=i,path=json.loads(plan),ok=bool(v)) for i,plan,v in db.execute('SELECT id,plan,success FROM receipts ORDER BY id')]
        r=subprocess.run(['node',str(Path(__file__).with_name('cain_refutacao_graph.cjs'))],input=json.dumps(events),encoding='utf-8',capture_output=True,check=True,timeout=12)
        graph=json.loads(r.stdout)
        if graph.get('projeto')!=DOMAIN:raise ValueError('invalid graph')
        db.execute('INSERT INTO graph VALUES (1,?) ON CONFLICT(id) DO UPDATE SET state=excluded.state',(json.dumps(graph),))
