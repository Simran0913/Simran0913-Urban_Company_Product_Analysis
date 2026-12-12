import unittest, tempfile, csv
from pathlib import Path
from fastapi.testclient import TestClient
from main import app, engine
from engine import classify, process, Engine, audit_metrics
class TestEngine(unittest.TestCase):
    def setUp(self):self.c=TestClient(app)
    def test_stats(self):
        s=self.c.get('/api/stats').json();self.assertEqual(s['demo'],engine.data['demo']);self.assertEqual(s['total'],sum(c['count'] for c in s['clusters']));self.assertEqual(s['raw'],sum(v['raw'] for v in s['sources'].values()));self.assertIsNone(s['audit']['precision'])
        for c in s['clusters']:self.assertAlmostEqual(c['score'],c['share']*c['severity']/3*c['factor']*.95*400,places=2)
    def test_reviews(self):
        r=self.c.get('/api/reviews?size=3&severity=3').json();self.assertLessEqual(len(r['items']),3);self.assertTrue(all(x['severity']==3 and x['quote'] in x['text'] for x in r['items']));self.assertEqual(self.c.get('/api/reviews?q=qzxv_not_present_8d937511c9fe4a3b').json()['total'],0)
        if r['items']:self.assertEqual(self.c.get('/api/reviews/'+r['items'][0]['id']).status_code,200)
    def test_ask(self):
        a=self.c.post('/api/ask',json={'question':'biggest opportunity'}).json();
        if not engine.rows:
            self.assertFalse(a['evidence']);self.assertIn('No verified',a['text']);return
        self.assertTrue(a['evidence']);self.assertIn('DEMO' if engine.data['demo'] else 'Exploratory',a['text']);self.assertTrue(all(e['quote'] in engine.by_id[e['id']]['text'] for e in a['evidence']));self.assertFalse(self.c.post('/api/ask',json={'question':'qzxv_not_present_8d937511c9fe4a3b'}).json()['evidence']);self.assertIn('longitudinal',self.c.post('/api/ask',json={'question':'repeat booking in 90 days'}).json()['text'])
    def test_stream(self):
        a=self.c.post('/api/chat',json={'question':'price'});self.assertIn('text/event-stream',a.headers['content-type']);self.assertIn('"type": "evidence"',a.text);self.assertIn('"type":"done"',a.text)
    def test_live(self):
        a=self.c.post('/api/analyze',json={'text':'Booking cancelled, email me at name@example.com','rating':1}).json();self.assertEqual(a['severity'],3);self.assertNotIn('name@example.com',a['quote']);self.assertTrue(a['relevant']);self.assertEqual(self.c.post('/api/analyze',json={'text':'abc'}).status_code,422)
    def test_csv_and_audit(self):
        for name in ['reviews','audit']:self.assertEqual(self.c.get('/api/export/'+name+'.csv').status_code,200)
        self.assertEqual(audit_metrics([{'expected':True,'predicted':True},{'expected':True,'predicted':False}])['recall'],.5)
    def test_ingest(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'in.csv';o=Path(d)/'out.json'
            p.write_text('source,rating,review_text,gold_relevant\nPlay Store,1,Booking failed,true\nApp Store,1,Booking failed,true\nApp Store,5,Excellent weather,false\n',encoding='utf-8')
            r=process(p,o);self.assertEqual(len(r['reviews']),1);self.assertEqual(r['duplicates'],1);self.assertFalse(r['demo']);self.assertEqual(r['audit']['precision'],1);self.assertEqual(Engine(o).stats()['raw'],3)
if __name__=='__main__':unittest.main()
