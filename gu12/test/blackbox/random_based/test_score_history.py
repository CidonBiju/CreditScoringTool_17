"""#13: reproducible random histories compared with an independent calendar."""

import random
import unittest
from datetime import date, timedelta
from unittest.mock import patch

from scoring.credit_scoring import format_score_history


@patch("scoring.credit_scoring.date")
class RandomHistory(unittest.TestCase):
    def test_sparse_and_dense_calendars(self, clock):
        rng = random.Random(1301)
        for case in range(150):
            today = date(rng.randint(2000, 2030), rng.randint(1, 12), 1)
            clock.today.return_value = today
            months = rng.randint(1, 12)
            # Walk back through real calendar dates, including leap years.
            labels = []
            cursor = today
            for _ in range(18):
                labels.append(cursor.strftime("%Y-%m"))
                cursor = (cursor - timedelta(days=1)).replace(day=1)
            scores = {label: rng.randint(300, 850) for label in labels if rng.random() < 0.55}
            history = [{"month": key, "score": score} for key, score in scores.items()]
            with self.subTest(case=case, today=today, months=months):
                chart = format_score_history(history, months)
                if not set(labels[:months]).intersection(scores):
                    self.assertEqual(chart, "No scores in this period.")
                    continue
                rows = chart.splitlines()[1:]
                self.assertEqual(len(rows), months)
                for label, row in zip(reversed(labels[:months]), rows):
                    if label not in scores:
                        self.assertEqual(row, label + " | No score")
                    else:
                        score = scores[label]
                        width = len(range(310, score + 1, 10))
                        self.assertEqual(row, (f"{label} | {score} | " + "#" * width).rstrip())

    def test_invalid_mutations(self, clock):
        rng = random.Random(1302)
        clock.today.return_value = date(2026, 12, 31)
        for case in range(100):
            row = {"month": f"2026-{rng.randint(1, 12):02d}", "score": rng.randint(300, 850)}
            history, months = [row], rng.randint(1, 12)
            mutation = rng.randrange(8)
            if mutation == 0:
                months = rng.choice([-1, 0, 13, True])
            elif mutation == 1:
                history = rng.choice([None, {}, ""])
            elif mutation == 2:
                history = [rng.choice([None, 42, []])]
            elif mutation == 3:
                row["month"] = rng.choice([None, "bad", "2026-13"])
            elif mutation == 4:
                row["month"] = "0000-01"
            elif mutation == 5:
                row["month"] = f"2027-{rng.randint(1, 12):02d}"
            elif mutation == 6:
                history.append(row.copy())
            else:
                row["score"] = rng.choice([299, 851, None, False])
            with self.subTest(case=case, mutation=mutation), self.assertRaises(ValueError):
                format_score_history(history, months)
