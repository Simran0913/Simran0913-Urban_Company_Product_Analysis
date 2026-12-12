import unittest
from fastapi.testclient import TestClient
from main import app, engine
from business import signals
from pm import report

class BusinessTests(unittest.TestCase):
    def setUp(self): self.client=TestClient(app)
    def test_counts_and_filter(self):
        b=self.client.get('/api/business-summary').json()
        self.assertEqual(b['sample'],len(engine.rows))
        for s in b['signals']:
            matches=self.client.get('/api/reviews',params={'signal':s['id'],'size':2}).json()
            self.assertEqual(matches['total'],s['count'])
            self.assertTrue(all(s['id'] in signals(x['text']) for x in matches['items']))
        self.assertEqual(b['repeat_known'],0)
    def test_conservative_signals(self):
        self.assertIn('local_alternative',signals('I got it repaired by a local technician.'))
        self.assertIn('category_gap',signals('I did not know that Urban Company offers other services.'))
        self.assertNotIn('category_gap',signals('The technician was not aware of the new valve.'))
        self.assertNotIn('time_pressure',signals('It benefits both of us.'))
        self.assertIn('instahelp',signals('Insta Help was cancelled.'))
        self.assertIn('hardware',signals('Bought a Native water purifier.'))
    def test_pm_questions(self):
        for q,term in [('Why do satisfied customers not return within 90 days?','satisfaction'),('What triggers the next home service need?','need triggers'),('What separates repeat and non-repeat customers?','Longitudinal'),('Why do customers choose familiar local providers?','alternatives'),('What do customers expect after service completion?','Post-service'),('Does category awareness prevent repeat bookings?','Category-awareness'),('What barriers affect working couples?','candidate segment'),('What contradictory evidence challenges our hypotheses?','Counterevidence'),('What evidence is available across cities?','city-level')]:
            a=self.client.post('/api/ask',json={'question':q}).json()
            self.assertIn(term.lower(),a['text'].lower(),q)
            self.assertTrue(all(e['quote'] in engine.by_id[e['id']]['text'] for e in a['evidence']))
    def test_old_scores_preserved(self):
        self.assertEqual(engine.pm,report(engine.rows))
    def test_live(self):
        a=self.client.post('/api/analyze',json={'text':'I did it myself after the service. No need to book now.'}).json()
        self.assertIn('After-service expectation / support wording',a['business_signals'])
        self.assertEqual(a['repeat_90'],'unknown')
