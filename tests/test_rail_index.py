import json
from collections import defaultdict
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.build_gtfs import OFFSET, write_rail


class RailIndexTest(unittest.TestCase):
    def test_pairs_share_trip_and_respect_boarding_direction_and_midnight(self):
        stops = {key: (str(i), key, None, None, '') for i, key in enumerate('ABCD', 1)}
        trips = {
            'late': {'agencyId': '2', 'serviceMask': 1 << (OFFSET - 1), 'stops': [
                [3, 'C', 1650, 1651, '0', '0'],
                [1, 'A', 1630, 1631, '0', '1'],
                [2, 'B', 1640, 1641, '1', '0'],
            ]},
            'onward': {'agencyId': '2', 'serviceMask': 1 << OFFSET, 'stops': [
                [1, 'C', 500, 501, '0', '0'], [2, 'D', 520, 521, '0', '0'],
            ]},
        }
        lines = defaultdict(list)
        with TemporaryDirectory() as tmp:
            filename = write_rail(Path(tmp), trips, stops, {'2': {'name': 'רכבת ישראל'}},
                                  date(2026, 12, 9), 'test', lines)
            data = json.loads((Path(tmp) / filename).read_text())
        self.assertEqual(set(data['trips']), {'late', 'onward'})
        self.assertEqual({pair['destination'] for pair in lines['רכבת 1']}, {'B', 'C'})
        self.assertNotIn('רכבת 2', lines)
        self.assertEqual([pair['destination'] for pair in lines['רכבת 3']], ['D'])
        self.assertEqual(data['trips']['late']['stops'][0][3], 1631)
        self.assertEqual(data['serviceStart'], '2026-12-06')
        self.assertEqual(lines['רכבת 1'][1]['journeys'], [['late', 0, 2]])
