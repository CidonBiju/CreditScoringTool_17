import random
import tempfile
import unittest
from pathlib import Path

from ingestion.applicant_storage import save_applicant_record, serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM106RandomBased(unittest.TestCase):
    """US-M1-06: Seeded random-based append tests."""

    def test_seeded_random_rows_append_without_data_loss(self) -> None:
        rng = random.Random(106)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            total = 12
            for i in range(total):
                app = CreditApplicant(
                    applicant_id=f"APP-{rng.randint(1000, 9999)}-{i}",
                    name=f"User {i}",
                    age=rng.randint(18, 95),
                )
                row = serialize_applicant(app)
                self.assertTrue(save_applicant_record(row, str(path)))

            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), total)


if __name__ == "__main__":
    unittest.main()