import random
import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import load_applicant_records, save_applicant_record, serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM107RandomBased(unittest.TestCase):
    """US-M1-07: Seeded random-based round-trip load tests."""

    def test_seeded_random_saved_rows_loaded_verbatim(self) -> None:
        rng = random.Random(107)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            expected = []
            for i in range(10):
                app = CreditApplicant(
                    applicant_id=f"APP-{rng.randint(100, 999)}-{i}",
                    name=f"User {i}",
                    age=rng.randint(18, 90),
                )
                row = serialize_applicant(app)
                save_applicant_record(row, str(path))
                expected.append(row)

            self.assertEqual(load_applicant_records(str(path)), expected)


if __name__ == "__main__":
    unittest.main()