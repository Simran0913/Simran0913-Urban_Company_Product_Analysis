import unittest
from fastapi.testclient import TestClient
from main import app
from pm import enrich,report
class PMTests(unittest.TestCase):
    def test_unknown(self):
        a=enrich('I used my regular cleaner after a good service')
        self.assertIn('H3',a['hypotheses']);self.assertEqual(a['repeat_90'],'unknown');self.assertEqual(a['evidence_direction'],'unknown')
    def test_positive_signal(self):
        c=TestClient(app);a=c.post('/api/analyze',json={'text':'I did not know about other services but my service was good','rating':5}).json();self.assertTrue(a['relevant']);self.assertIn('H2',a['hypotheses'])
    def test_empty(self):
        self.assertTrue(all(x['score'] is None for x in report([])['solutions']))
    def test_filter(self):
        c=TestClient(app);r=c.get('/api/reviews?hypothesis=H3&repeat_90=unknown').json();self.assertTrue(all('H3' in x['hypotheses'] and x['repeat_90']=='unknown' for x in r['items']))
    def test_ranking(self):
        c=TestClient(app);r=c.get('/api/stats').json()['pm'];self.assertEqual(len(r['hypotheses']),10);self.assertEqual(len(r['solutions']),6);self.assertTrue(all(x['score'] is None or 0<=x['score']<=100 for x in r['hypotheses']))
