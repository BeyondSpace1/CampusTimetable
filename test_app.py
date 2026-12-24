import unittest
from rules import conflicts, records, clean

class ScheduleTests(unittest.TestCase):
    def test_demo(self):
        for row in records:
            self.assertEqual(clean(row), row)
            self.assertFalse(conflicts(row, records))

    def test_room_and_batch(self):
        first, parallel = records[:2]
        self.assertTrue(conflicts(dict(parallel, room=first['room']), [first]))
        self.assertTrue(conflicts(dict(parallel, group='II-A'), [first]))
        self.assertTrue(conflicts(dict(parallel, teacher='T01'), [first]))
        self.assertFalse(conflicts(parallel, [first]))

    def test_end(self):
        with self.assertRaises(ValueError):
            clean(dict(records[0], start=10, length=2))
