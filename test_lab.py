import unittest
from test_api import call

class LabTests(unittest.TestCase):
    def setUp(self):
        self.d=call('lab')
        self.row=self.d['medians']
    def test_labels(self):
        p=call('lab',self.row)['condition']
        self.assertEqual(len(p['scores']),7)
        self.assertAlmostEqual(sum(p['scores'].values()),1)
        self.assertEqual(p['label'],max(p['scores'],key=p['scores'].get))
    def test_shap(self):
        for p in call('lab',self.row).values():
            self.assertAlmostEqual(p['base']+sum(p['effects'].values()),p['raw'])
    def test_invalid(self):
        for x in [-1,110,None,True,'high']:
            call('lab',{**self.row,'Oxygen Saturation':x},422)
    def test_target(self):
        for k in ['LengthOfStay','Medical Condition','noise_col']:
            call('lab',{**self.row,k:2},422)
    def test_selection(self):
        c,s=self.d['condition'],self.d['stay']
        self.assertEqual(c['selected'],max(c['validation'],key=lambda k:c['validation'][k]['macroF1']))
        self.assertEqual(s['selected'],min(s['validation'],key=lambda k:s['validation'][k]['MAE']))
        self.assertEqual(sum(map(sum,c['matrix'])),c['testN'])
        self.assertEqual(sum(self.d['counts'].values()),25500)
class MonitoringTests(unittest.TestCase):
    def test_drift(self):
        import tempfile,os
        from unittest.mock import patch
        from drift import observe
        from lab import lab,simulate
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'LAB_DB':tmp+'/trial.sqlite'}):
            simulate(lab['medians'],demo=True)
            self.assertEqual(observe()['n'],0)
            for _ in range(99):r=observe(lab['medians'])
            self.assertFalse(r['psi'])
            self.assertGreater(observe(lab['medians'])['psi']['Age'],.2)
