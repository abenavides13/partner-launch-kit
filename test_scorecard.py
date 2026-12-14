import io
import unittest

from scorecard import summarize

HEADER = 'cohort,eligible_workspaces,demo_clicks,first_generation_7d\n'


class ScorecardTests(unittest.TestCase):
    def test_separates_interest_and_activation(self):
        out = summarize(io.StringIO(HEADER + 'email,100,31,18\n'))
        self.assertEqual(out, [('email', 100, 0.31, 0.18)])

    def test_allows_activation_without_demo(self):
        out = summarize(io.StringIO(HEADER + 'in_app,10,0,4\n'))
        self.assertEqual(out, [('in_app', 10, 0.0, 0.4)])

    def test_rejects_invalid_counts(self):
        for row in ('email,0,0,0', 'email,10,5,11', 'email,10,-1,1', 'email,10,0,x'):
            with self.subTest(row=row), self.assertRaises(ValueError):
                summarize(io.StringIO(HEADER + row + '\n'))

    def test_rejects_duplicate_cohorts(self):
        with self.assertRaises(ValueError):
            summarize(io.StringIO(HEADER + 'email,10,2,1\nemail,10,2,1\n'))
