import json
from pathlib import Path
import sqlite3
import unittest

from run_adoption import build, report


class AdoptionTests(unittest.TestCase):
    def setUp(self):
        self.feeds = json.loads(Path(__file__).with_name('demo-feeds.json').read_text())

    def summarize(self):
        connection = sqlite3.connect(':memory:')
        self.addCleanup(connection.close)
        return build(connection, self.feeds)

    def test_one_row_per_eligible_workspace_and_no_join_fanout(self):
        rows = self.summarize()
        self.assertEqual(len(rows), 6)
        self.assertEqual((rows[0]['clicks'], rows[0]['successes']), (2, 2))
        self.assertFalse(any(r['workspace_id'] == 'W07' for r in rows))

    def test_only_live_feature_and_window_count(self):
        rows = {r['workspace_id']: r for r in self.summarize()}
        self.assertEqual(rows['W04']['clicks'], 0)
        self.assertEqual(rows['W04']['successes'], 0)
        self.assertEqual(rows['W06']['successes'], 0)

    def test_actions_and_report_are_distinct_from_clicks(self):
        rows = self.summarize()
        self.assertEqual(rows[1]['next_action'], 'Product: investigate failed attempt')
        self.assertEqual(rows[2]['next_action'], 'Account team: offer a guided trial')
        self.assertIn('**3** clicked · **2** adopted', report(self.feeds, rows))

    def test_rejects_unknown_workspace(self):
        self.feeds['campaign'][0][1] = 'UNKNOWN'
        with self.assertRaises(sqlite3.IntegrityError):
            self.summarize()

    def test_rejects_duplicate_event(self):
        self.feeds['activity'].append(self.feeds['activity'][0])
        with self.assertRaises(sqlite3.IntegrityError):
            self.summarize()
