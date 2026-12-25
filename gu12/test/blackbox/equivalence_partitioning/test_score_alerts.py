"""#15: representative applicant histories and malformed inputs."""

import unittest
from copy import deepcopy

from scoring.credit_scoring import check_score_drop_alert


class AlertPartitions(unittest.TestCase):
    def setUp(self):
        self.latest = {"month": "2025-05", "score": 630}
        self.prior = {"month": "2025-04", "score": 670}

    def test_alert_names_months_scores_size_and_next_step(self):
        history = [self.latest, self.prior]
        original = deepcopy(history)
        self.assertEqual(check_score_drop_alert(history), (
            "Your credit score dropped by 40 points from 670 (2025-04) to 630 (2025-05). "
            "Check your credit report for errors or unfamiliar activity."
        ))
        self.assertEqual(history, original)

    def test_small_drop_no_change_and_rise(self):
        for score in (640, 630, 570):
            with self.subTest(previous=score):
                self.assertEqual(check_score_drop_alert([self.latest, dict(self.prior, score=score)]), "")

    def test_insufficient_or_nonconsecutive_records(self):
        for history in ([], [self.latest], [self.latest, dict(self.prior, month="2025-03")]):
            with self.subTest(history=history):
                self.assertEqual(check_score_drop_alert(history), "")

    def test_old_drop_is_not_repeated_after_recovery(self):
        history = [{"month": "2025-06", "score": 645}, self.latest, self.prior]
        self.assertEqual(check_score_drop_alert(history), "")

    def test_bad_containers_entries_and_missing_fields(self):
        for history in (None, {}, (), [False], [self.latest, None], [{}], [{"score": 700}],
                        [{"month": "2025-04"}]):
            with self.subTest(history=history), self.assertRaises(ValueError):
                check_score_drop_alert(history)

    def test_invalid_months_and_scores(self):
        for month in (None, "2025-4", "0000-01", "2025-00", "9999-12"):
            with self.subTest(month=month), self.assertRaises(ValueError):
                check_score_drop_alert([dict(self.latest, month=month), self.prior])
        for score in (299, 851, True, 670.0, "670", None):
            with self.subTest(score=score), self.assertRaises(ValueError):
                check_score_drop_alert([self.latest, dict(self.prior, score=score)])

    def test_duplicate_and_reversed_months(self):
        for history in ([self.latest, self.latest], [self.prior, self.latest]):
            with self.subTest(history=history), self.assertRaises(ValueError):
                check_score_drop_alert(history)
