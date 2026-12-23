import json
import random
import unittest

from ingestion.applicant_storage import serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM105RandomBased(unittest.TestCase):
    """US-M1-05: Seeded random-based serialization tests."""

    def test_seeded_random_applicants_produce_single_line_json_rows(self) -> None:
        rng = random.Random(105)
        for i in range(10):
            app = CreditApplicant(
                applicant_id=f"id-{rng.randint(100, 999)}-{i}",
                name=f"Applicant {i}",
                age=rng.randint(18, 99),
            )
            row = serialize_applicant(app)
            self.assertNotIn("\n", row)
            parsed = json.loads(row)
            self.assertEqual(parsed["age"], app.age)


if __name__ == "__main__":
    unittest.main()