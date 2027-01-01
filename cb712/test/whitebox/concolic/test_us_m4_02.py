import unittest

from decision.risk_decision import validate_application
from ...validation_cases import AMOUNT, PURPOSE, REQUEST, SCORE, TERM, loan
from ...validation_trace import capture


class TestConcolicValidation(unittest.TestCase):
    def test_negate_observed_predicates(self):
        score, request = 750, loan()
        result, _, paths = capture(lambda: validate_application(score, request))
        self.assertEqual(result, [])
        (seed_path,) = paths

        # Solutions of each negated predicate with the earlier constraints fixed.
        # The first result at each seed predicate is supplied by the actual trace.
        alternatives = {
            1: ("score", None, SCORE),
            2: ("score", 851, SCORE),
            3: ("request", [], REQUEST),
            4: ("amount", True, AMOUNT),
            5: ("amount", 0, AMOUNT),
            6: ("amount", float("inf"), AMOUNT),
            7: ("term_months", True, TERM),
            8: ("term_months", 0, TERM),
            9: ("purpose", None, PURPOSE),
            10: ("purpose", " ", PURPOSE),
        }
        self.assertEqual([number for number, _ in seed_path], list(alternatives))
        explored = set(seed_path)
        for index, (predicate, outcome) in enumerate(seed_path):
            field, value, error = alternatives[predicate]
            candidate = {"score": score, "request": request}
            if field in candidate:
                candidate[field] = value
            else:
                candidate["request"] = {**request, field: value}

            with self.subTest(predicate=predicate):
                result, _, paths = capture(
                    lambda: validate_application(candidate["score"], candidate["request"])
                )
                (observed,) = paths
                opposite = "jump" if outcome == "next" else "next"
                self.assertEqual(result, [error])
                self.assertEqual(observed[:index], seed_path[:index])
                self.assertEqual(observed[index], (predicate, opposite))
                self.assertNotIn(observed[index], explored)
                explored.update(observed)
