import unittest
from fastapi.testclient import TestClient
from main import app
from engine import audit_metrics
class ValidationTests(unittest.TestCase):
    def test_coverage(self):
        s=TestClient(app).get('/api/stats').json()
        self.assertEqual(s['unresolved_count']+s['resolved_count']+s['unknown'],s['total'])
        for c in s['clusters']:
            self.assertEqual(c['count'],c['unresolved_count']+c['resolved_count']+c['unknown'])
            self.assertEqual(c['known_count'],c['unresolved_count']+c['resolved_count'])
    def test_distinct_audits(self):
        s=TestClient(app).get('/api/stats').json()
        self.assertEqual(s['audit']['sample'],0)
        self.assertIsNone(s['audit']['precision'])
        self.assertIsNone(s['pilot']); self.assertEqual(len(s['golden_sample']),20); self.assertEqual(sum(x['predicted'] for x in s['golden_sample']),10)
    def test_zero_f1_not_missing(self):
        self.assertEqual(audit_metrics([{'expected':True,'predicted':False}])['f1'],0)
        self.assertIsNone(audit_metrics([])['f1'])
