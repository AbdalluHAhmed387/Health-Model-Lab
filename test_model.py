import itertools
import json
import unittest
from pathlib import Path
from main import model, scores, terms, lookup, classify

class ArtifactTests(unittest.TestCase):
    def test_exhaustive_index(self):
        for i, values in enumerate(itertools.product(*terms.values())):
            self.assertEqual(scores[i],lookup(dict(zip(terms,values))))
        self.assertEqual(i+1,66560)

    def test_reference(self):
        r=classify(model['reference'])
        self.assertTrue(all(x==0 for x in r['effects'].values()))

    def test_selection(self):
        evidence=json.loads(Path('benchmark.json').read_text())
        results=evidence['comparison']
        self.assertEqual(len(results),6)
        self.assertEqual(max(results,key=lambda k:results[k]['validation_ap']),model['name'])
        self.assertEqual(results[model['name']]['test'],model['metrics'])
        self.assertEqual(len(evidence['votes']),26)
        for trial in evidence['trials'].values():
            for candidate in trial:
                self.assertEqual(len(candidate['folds']),3)
        for result in results.values():
            self.assertEqual(sum(map(sum,result['test']['matrix'])),model['splits']['test']['n'])
