import unittest
import train


class TrainingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = train.dataset()

    def test_disjoint_paired_splits(self):
        seen = set()
        for name, expected in [('train',800),('validation',200),('test',400),('stress',400)]:
            rows = self.data[name]
            self.assertEqual(len(rows), expected)
            for open_part, solid in zip(rows[::2],rows[1::2]):
                self.assertNotIn(open_part['seed'], seen)
                seen.add(open_part['seed'])
                self.assertEqual(open_part['seed'],solid['seed'])
                self.assertEqual(open_part['args'],solid['args'])
                self.assertFalse(open_part['solid'])
                self.assertTrue(solid['solid'])

    def test_light_coverage(self):
        for name, rows in self.data.items():
            levels = [row['args'][0] for row in rows]
            lo,hi = (.24,1.81) if name == 'stress' else (.5,1.45)
            self.assertTrue(all(lo <= x <= hi for x in levels))
            self.assertGreater(max(levels)-min(levels),.9*(hi-lo))

    def test_metrics_direction(self):
        result = train.metrics([0,0,1,1,1],[1,0,1,0,0])
        self.assertEqual(result,dict(tp=1, fp=1, tn=1, fn=2, accuracy=.4, precision=.5, recall=.333333))

    def test_undefined_and_malformed_metrics(self):
        self.assertIsNone(train.metrics([0],[0])['precision'])
        self.assertIsNone(train.metrics([0],[0])['recall'])
        for args in [([],[]), ([1],[0,0])]:
            with self.assertRaises(ValueError):
                train.metrics(*args)

    def test_small_separable_fixture_and_constant_column(self):
        rows = [dict(x=[1,9],solid=False),dict(x=[5,9],solid=True)]
        model = train.train(rows,rows)
        for row in rows:
            self.assertEqual(set(train.classify(row,model).values()),{row['solid']})

    def test_training_does_not_change_feature_rows(self):
        rows = self.data['train']
        before = [list(r['x']) for r in rows]
        model = train.fit(rows,iterations=3)
        self.assertEqual(before, [r['x'] for r in rows])
        self.assertEqual(len(model['weights']), 2)
