import unittest

from ingestion.applicant_storage import parse_applicant_records


class TestUSM108ConditionTesting(unittest.TestCase):
    """US-M1-08: Condition tests for fallback casting on malformed numeric fields."""

    def test_malformed_numbers_and_bool_age_fall_back(self) -> None:
        row = '{"applicant_id":"app-9","name":"Dan","age":true,"monthly_income":"nan"}'
        parsed, skipped = parse_applicant_records([row])
        self.assertEqual(skipped, [])
        self.assertEqual(parsed[0].applicant_id, "APP-9")
        self.assertEqual(parsed[0].age, 0)
        self.assertEqual(parsed[0].monthly_income, 0.0)


if __name__ == "__main__":
    unittest.main()