import csv,http.client,json,math,re,tempfile,threading,unittest
from pathlib import Path
from heureka.server import make_server
from heureka.workspace import Workspace
from heureka.temporal_learning import forecast

def spec(y,refs=()):
    y=list(y)
    return {'operation':'temporal_adaptive','x':list(range(len(y))),'y':list(y),'evidence_ids':list(refs)}

class TestTemporalLearning(unittest.TestCase):
    def test_holdout_families_and_frozen_prefix(self):
        with tempfile.TemporaryDirectory() as d:
            w=Workspace(Path(d)/'lab.db')
            train=[w.run(6,spec(f(i) for i in range(160))) for f in (
                lambda i: math.sin(.18*i)+.2*math.sin(.6*i),
                lambda i: .025*i+.25*math.cos(.22*i))]
            self.assertTrue(all(r['status']=='executado' for r in train),train)
            ids=[r['id'] for r in train]
            datasets={
                'quadratic_drift':[.0004*(i-50)**2+.015*math.sin(.24*i) for i in range(176)],
                'damped_oscillation':[math.exp(-i/130)*math.cos(.37*i) for i in range(184)],
                'switching_steps':[float((i//(3+i//90))%3) for i in range(196)],
            }
            with (Path(__file__).parents[1]/'examples/real/sunspots.csv').open(encoding='utf-8') as f:
                datasets['sunspots_existing']=[float(r['sunspots']) for r in csv.DictReader(f)]
            summary={}
            for name,y in datasets.items():
                q=w.run(6,spec(y,ids))
                self.assertEqual(q['status'],'executado',q)
                r=q['result'];summary[name]=r['rmse']
                self.assertEqual(q['result']['source_evidence_ids'],ids)
                self.assertEqual(len(r['observations']),r['holdout_n'])
                modified=y[:];point=r['training_n']+3;modified[point]+=1000
                v=forecast(spec(modified),r['initial_weights'])
                self.assertEqual(r['observations'][:4],v['observations'][:4])
                self.assertAlmostEqual(sum(r['final_weights']),1)
            graph=w.run(19,{})['result']
            self.assertTrue(any(e['type']=='prior_temporal' and e['from']==ids[0] for e in graph['edges']))
            self.assertEqual(w.run(6,spec(train[0]['data']['y'],ids))['status'],'falha')
            self.assertTrue(w.audit()['integrity_ok'])
            print('HEUREKA_HOLDOUT',json.dumps(summary,sort_keys=True))
    def test_live_http_workbench(self):
        with tempfile.TemporaryDirectory() as d,make_server(0,Path(d)/'server.db') as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                c=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=15)
                c.request('GET','/')
                page=c.getresponse().read().decode()
                token=re.search('name="heureka-token" content="([^"]+)"',page)[1]
                c.request('POST','/api/run',json.dumps({'bench':6,'data':spec(math.sin(i/7) for i in range(100))}),
                          {'X-Heureka-Token':token,'Content-Type':'application/json'})
                reply=c.getresponse();self.assertEqual(reply.status,200)
                record=json.loads(reply.read())
                self.assertEqual(record['status'],'executado')
                self.assertEqual(record['result']['schema'],'heureka.temporal-learning/1')
                c.close()
            finally:
                server.shutdown();thread.join()
