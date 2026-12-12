import unittest,csv,io,sqlite3
from fastapi.testclient import TestClient
from main import app,engine,raw_connection
from contextlib import closing
class CorpusTests(unittest.TestCase):
    def setUp(self):self.c=TestClient(app)
    def test_accounting(self):
        b=engine.data['bulk'];self.assertEqual(sum(b['input_counts'].values()),120000);self.assertEqual(b['unique_review_rows'],120000);self.assertEqual(b['bulk_analyzed']+b['repeated_text']+b['excluded_no_signal']+b['missing'],120000);self.assertEqual(sum(b['rating_counts'].values()),120000);self.assertEqual(len(engine.rows),53611);self.assertEqual(len(engine.by_id),len(engine.rows))
    def test_only_supplied_source(self):
        self.assertEqual(list(engine.data['sources']),['Google Play Store']);self.assertNotIn('pilot',engine.data)
        for route in ['/api/catalog','/api/catalog/stats','/api/public-inputs','/api/adjacent']:
            self.assertEqual(self.c.get(route).status_code,404)
    def test_raw_pagination(self):
        x=self.c.get('/api/uc-raw?rating=1&page=2').json();self.assertEqual(x['total'],46444);self.assertEqual(len(x['items']),20);self.assertTrue(all(r['rating']==1 for r in x['items']))
    def test_raw_filtered_export(self):
        r=self.c.get('/api/export/uc-raw.csv?q=local%20provider'); rows=list(csv.DictReader(io.StringIO(r.text.lstrip('\ufeff'))));self.assertEqual(len(rows),self.c.get('/api/uc-raw?q=local%20provider').json()['total']);self.assertTrue(all('local provider' in x['text'].lower() for x in rows))
    def test_links(self):
        with closing(raw_connection()) as c:
            self.assertEqual(c.execute('select count(*) from reviews').fetchone()[0],120000);self.assertTrue(all(r[0] in engine.by_id for r in c.execute("select analysis_id from reviews where analysis_id!=''")))
        self.assertTrue(all(set(r['barrier_hypotheses'])<=set(r['hypotheses']) for r in engine.rows))
    def test_golden_sample(self):
        self.assertEqual(len(engine.data['golden_sample']),20);self.assertEqual(engine.data['audit']['sample'],0)
    def test_summary(self):
        x=self.c.get('/api/datasets').json();self.assertEqual(x,{'total':120000,'uc_raw':120000,'uc_analyzed':53611});self.assertIn('120,000',self.c.post('/api/ask',json={'question':'Show all datasets and total records'}).json()['text'])
    def test_missing_fields(self):
        self.assertEqual(engine.business.report['repeat_known'],0);self.assertEqual(engine.business.report['household_known'],0)

class AccuracyRegression(unittest.TestCase):
    def setUp(self):self.c=TestClient(app)
    def analyze(self,text,rating=2):
        res=self.c.post('/api/analyze',json={'text':text,'rating':rating})
        self.assertEqual(res.status_code,200);return res.json()
    def test_owner_of_busy_time(self):
        for t in ['Customer support line was busy all day.', 'The technician postponed my visit because he was busy.', 'Both are working properly after the AC repair.', 'There are no time slots for this weekend.', 'They even said we have no time to clean.']:
            self.assertNotIn('H6',self.analyze(t)['hypotheses'],t)
        for t in ['We both work full time. It is hard to coordinate household chores around our schedules.', 'Both of us work and we keep putting off getting the bathroom cleaned.', 'Hum dono job karte hain, ghar ke kaam ke liye waqt nahi milta.']:
            self.assertIn('H6',self.analyze(t)['hypotheses'],t)
    def test_same_rating_gate(self):
        for k in range(1,6):
            r=self.analyze('Both of us work and we keep putting off the chores.',k)
            self.assertEqual(r['barrier_hypotheses'],r['hypotheses'] if k<=2 else [])
    def test_live_context(self):
        self.assertNotIn('H2',self.analyze('I never knew that Urban Company is such a worst service')['hypotheses'])
        self.assertIn('H2',self.analyze('I did not know that UC also offers plumbing')['hypotheses'])
        self.assertIn('H7',self.analyze('Charges are high before and after booking')['hypotheses'])
        self.assertIn('H3',self.analyze('I called the electrician I already know. No issues.',5)['hypotheses'])
        self.assertTrue(self.analyze('I received my refund and the issue was resolved.',4)['resolved'])
        self.assertIs(self.analyze('My refund was not received.')['resolved'],False)
        self.assertEqual(self.analyze('The app did not crash and booking was easy.',5)['severity'],1)
    def test_full_count_reconciliation(self):
        s=engine.stats();self.assertEqual(len({r['id'] for r in engine.rows}),s['total'])
        for h in s['pm']['hypotheses']:
            hits=[r for r in engine.rows if h['id'] in r['hypotheses']]
            self.assertEqual(len(hits),h['count'])
            self.assertEqual(sum(r['rating']<=2 for r in hits),h['barrier_count'])
        for concept in s['pm']['solutions']:
            ids=set(concept['hypotheses'])
            self.assertEqual(concept['count'],sum(bool(ids.intersection(r['barrier_hypotheses'])) for r in engine.rows))
        self.assertEqual(sum(x['count'] for x in s['clusters']),s['total'])
    def test_exports_use_evidence_filters(self):
        for q in [{'hypothesis':'H6','barrier':'true'},{'hypothesis':'H3','severity':2},{'signal':'no_need'},{'signal':'category_gap'},{'q':'no time','severity':3}]:
            r=self.c.get('/api/reviews',params=dict(q,size=100)).json()
            export=self.c.get('/api/export/reviews.csv',params=q)
            rows=list(csv.DictReader(io.StringIO(export.content.decode('utf-8-sig'))))
            self.assertEqual(r['total'],len(rows));self.assertEqual([x['id'] for x in rows[:100]],[x['id'] for x in r['items']])
    def test_assistant_scores_and_citations(self):
        x=engine.answer('Why did the Weekend Planner beat Service Discovery?')
        for idea in engine.pm['solutions']:
            if idea['name'] in ('AI weekend planner','Intelligent service discovery'):
                self.assertIn(idea['name'],x['text']);self.assertIn(str(idea['score']),x['text'])
        x=engine.answer('Show the source for 467 planning barriers')
        self.assertTrue(x['evidence'])
        for item in x['evidence']:
            row=engine.by_id[item['id']]
            self.assertIn('H6',row['barrier_hypotheses']);self.assertIn(item['quote'],row['text'])
        self.assertEqual(engine.answer('How many people returned within 90 days?')['evidence'],[])
    def test_constrained_search(self):
        reply=engine.answer('What do customers say about delays when booking an AC service?')
        self.assertTrue(reply['evidence'])
        for item in reply['evidence']:
            text=engine.by_id[item['id']]['text'].casefold()
            self.assertIn('delay',text);self.assertIn('book',text);self.assertRegex(text,r'\bac\b|air condition')
