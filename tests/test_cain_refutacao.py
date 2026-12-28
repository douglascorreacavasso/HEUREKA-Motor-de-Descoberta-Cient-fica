import json,sqlite3,tempfile,threading,unittest
from pathlib import Path
from contextlib import closing
from urllib.request import urlopen,Request
import numpy as np
from heureka.workspace import Workspace
from heureka.methods import counterexamples
from heureka.cain_refutacao import profile_path

def sample(offset=0):
    x=np.linspace(-2,2,100);y=2+x*.2+x*x
    xx=np.linspace(-1.91,.91,31);yy=2+xx*.2+xx*xx+offset
    return dict(operation='counterexamples',x=x.tolist(),y=y.tolist(),tolerance=.001,cain_scope='synthetic',source_id='development-fixture',cain_prospective=dict(x=xx.tolist(),y=yy.tolist(),source_id='independent-fixture',independent=True))

class CainRefutacaoTests(unittest.TestCase):
    def test_normal_pass_unchanged(self):
        d=sample();d['y']=(2+np.asarray(d['x'])).tolist()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'host.sqlite';w=Workspace(p)
            self.assertEqual(w.run(11,d)['result'],counterexamples(d))
            self.assertFalse(profile_path(p).exists())
    def test_prospective_positive_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'host.sqlite';w=Workspace(p);d=sample()
            res=w.run(11,d);r=res['result'];base=counterexamples(d)
            self.assertEqual({k:v for k,v in r.items() if k!='cain'},base)
            self.assertGreater(base['count'],0)
            c=r['cain'];self.assertEqual(c['status'],'prospective_tolerance_met')
            self.assertTrue(c['prospective']['passed'])
            self.assertEqual(c['prospective']['candidate_counterexamples'],0)
            self.assertGreater(c['prospective']['baseline_counterexamples'],0)
            self.assertEqual(c['prospective']['evaluated_models'],1)
            with closing(sqlite3.connect(profile_path(p))) as db:
                self.assertEqual(db.execute('SELECT COUNT(*) FROM receipts').fetchone()[0],1)
                graph=json.loads(db.execute('SELECT state FROM graph').fetchone()[0])
                self.assertEqual(sum(a['acertos'] for a in graph['arestas']),2)
            self.assertTrue(w.run(12,{'id':res['id']})['result']['same_result'])
            self.assertEqual(w.run(11,d)['result'],res['result'])
            changed=sample(8)
            self.assertEqual(w.run(11,changed)['result']['cain']['status'],'prospective_reused')
            with closing(sqlite3.connect(profile_path(p))) as db:
                self.assertEqual(db.execute('SELECT COUNT(*) FROM receipts').fetchone()[0],1)
                self.assertEqual(db.execute('SELECT COUNT(*) FROM holdouts').fetchone()[0],1)
    def test_prospective_labels_do_not_select_and_negative_saved(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            a=Workspace(p/'a.sqlite').run(11,sample())['result']['cain']
            b=Workspace(p/'b.sqlite').run(11,sample(8))['result']['cain']
            self.assertEqual(a['selected'],b['selected'])
            self.assertEqual(b['status'],'prospective_not_met')
            self.assertFalse(b['prospective']['passed'])
            with closing(sqlite3.connect(profile_path(p/'b.sqlite'))) as db:
                graph=json.loads(db.execute('SELECT state FROM graph').fetchone()[0])
                self.assertEqual(sum(a['erros'] for a in graph['arestas']),2)
    def test_no_prospective_or_overlap(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'host.sqlite';w=Workspace(p);d=sample();del d['cain_prospective']
            self.assertEqual(w.run(11,d)['result']['cain']['status'],'hypotheses_only')
            self.assertFalse(profile_path(p).exists())
            d=sample();d['cain_prospective']['source_id']=d['source_id']
            self.assertEqual(w.run(11,d)['result']['cain']['status'],'prospective_rejected')
            self.assertFalse(profile_path(p).exists())
            del d['cain_scope']
            self.assertEqual(w.run(11,d)['result'],counterexamples(d))
    def test_local_api(self):
        from heureka.server import make_server
        import re
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'api.sqlite'
            with make_server(0,p) as server:
                thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
                try:
                    url='http://127.0.0.1:'+str(server.server_port)
                    page=urlopen(url).read().decode()
                    # Read token as used by same-origin UI.
                    match=re.search(r'name=["\']heureka-token["\']\s+content=["\']([^"\']+)',page)
                    if not match:
                        match=re.search(r'content=["\']([^"\']+)["\']\s+name=["\']heureka-token',page)
                    self.assertIsNotNone(match)
                    req=Request(url+'/api/run',data=json.dumps(dict(bench=11,data=sample())).encode(),headers={'X-Heureka-Token':match.group(1),'Content-Type':'application/json'})
                    r=json.loads(urlopen(req).read())
                    self.assertEqual(r['result']['cain']['status'],'prospective_tolerance_met')
                finally:server.shutdown();thread.join()
if __name__=='__main__':unittest.main()
