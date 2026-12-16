import json
import tempfile
import unittest
from pathlib import Path
from helpdesk import Tracker


class StepHistoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'tickets.json'
        self.tracker = Tracker(self.path)
        self.tracker.create('Demo Wi-Fi issue', 'High')

    def test_persists_in_order_after_closing(self):
        self.tracker.add_step(1, 'Checked Wi-Fi settings')
        result = self.tracker.add_step(1, 'Retested connectivity')
        result['steps'].append('Unstored note')
        self.tracker.update(1, status='Closed', resolution='Reconnected')
        saved = Tracker(self.path).get(1)
        self.assertEqual(saved['steps'], ['Checked Wi-Fi settings', 'Retested connectivity'])
        self.assertEqual(saved['resolution'], 'Reconnected')

    def test_invalid_attempts_do_not_write(self):
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            self.tracker.add_step(1, '   ')
        with self.assertRaises(ValueError):
            self.tracker.add_step(2, 'Checked Wi-Fi settings')
        self.assertEqual(self.path.read_bytes(), before)

    def test_closed_ticket_must_be_reopened(self):
        self.tracker.update(1, status='Closed', resolution='Reconnected')
        with self.assertRaisesRegex(ValueError, 'Reopen'):
            self.tracker.add_step(1, 'Checked again')
        self.tracker.update(1, status='Open')
        self.tracker.add_step(1, 'Checked again')
        self.assertEqual(Tracker(self.path).get(1)['steps'], ['Checked again'])

    def test_legacy_ticket_without_steps(self):
        data = json.loads(self.path.read_text())
        del data[0]['steps']
        self.path.write_text(json.dumps(data))
        before = self.path.read_bytes()
        reopened = Tracker(self.path)
        self.assertEqual(reopened.get(1)['steps'], [])
        self.assertEqual(self.path.read_bytes(), before)
        reopened.add_step(1, 'Checked Wi-Fi settings')
        self.assertEqual(Tracker(self.path).get(1)['steps'], ['Checked Wi-Fi settings'])

    def test_invalid_history_is_not_overwritten(self):
        data = json.loads(self.path.read_text())
        data[0]['steps'] = ['']
        self.path.write_text(json.dumps(data))
        before = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, 'Invalid troubleshooting history'):
            Tracker(self.path)
        self.assertEqual(self.path.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
