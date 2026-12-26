import random
import unittest

from ingestion.applicant_storage import parse_applicant_records, serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM108RandomBased(unittest.TestCase):
    """US-M1-08: Seeded random-based round-trip parse tests."""

    def test_seeded_random_rows_round_trip_accurately(self) -> None:
        rng = random.Random(108)
        rows = []
        expected_ids = []
        for i in range(10):
            app_id = f"APP-{rng.randint(1000, 9999)}-{i}"
            expected_ids.append(app_id)
            app = CreditApplicant(applicant_id=app_id, name=f"User {i}", age=rng.randint(18, 90))
            rows.append(serialize_applicant(app))

        parsed, skipped = parse_applicant_records(rows)
        self.assertEqual(skipped, [])
        self.assertEqual([a.applicant_id for a in parsed], expected_ids)


if __name__ == "__main__":
    unittest.main()