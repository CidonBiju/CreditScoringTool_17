import unittest

from ingestion.applicant_storage import parse_applicant_records, serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM108LoopTesting(unittest.TestCase):
    """US-M1-08: Loop tests mixing valid and skipped rows."""

    def test_mixed_valid_and_invalid_rows_collected_separately(self) -> None:
        r1 = serialize_applicant(CreditApplicant(applicant_id="APP-1", name="One", age=20))
        r2 = serialize_applicant(CreditApplicant(applicant_id="APP-2", name="Two", age=21))
        parsed, skipped = parse_applicant_records(["{bad", r1, "", r2])
        self.assertEqual([a.applicant_id for a in parsed], ["APP-1", "APP-2"])
        self.assertEqual(len(skipped), 2)


if __name__ == "__main__":
    unittest.main()