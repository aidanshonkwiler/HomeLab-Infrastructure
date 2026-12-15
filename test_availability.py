import csv
import unittest
from pathlib import Path
from availability import summarize


def sample(tick, result="down"):
    return dict(tick=tick, service="demo", result=result)


class AvailabilityTests(unittest.TestCase):
    def test_fixture(self):
        with Path(__file__).with_name("checks.csv").open(newline="") as stream:
            self.assertEqual(summarize(csv.DictReader(stream)),
                             {"dashboard": (3, 2, 1, 2), "game": (6, 0, 0, 0)})

    def test_gap_and_unsorted_input(self):
        self.assertEqual(summarize([sample(3), sample(1)])["demo"], (0, 2, 1, 1))

    def test_recovery(self):
        rows = [sample(1), sample(2, "up"), sample(3)]
        self.assertEqual(summarize(rows)["demo"], (1, 2, 0, 1))

    def test_bad_inputs(self):
        for rows in ([], [sample(0)], [sample(1, "ok")], [sample(1), sample(1)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                summarize(rows)
