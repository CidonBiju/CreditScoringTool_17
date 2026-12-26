import unittest

from ingestion.applicant_storage import parse_applicant_records, serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM108BoundaryValue(unittest.TestCase):
    """US-M1-08: Boundary value tests for parse_applicant_records."""

    def test_empty_list_and_single_record_round_trip(self) -> None:
        parsed, skipped = parse_applicant_records([])
        self.assertEqual(parsed, [])
        self.assertEqual(skipped, [])

        row = serialize_applicant(CreditApplicant(applicant_id="APP-1", name="Alice", age=18))
        parsed, skipped = parse_applicant_records([row])
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0].applicant_id, "APP-1")
        self.assertEqual(skipped, [])

    def test_missing_applicant_id_skips_row(self) -> None:
        parsed, skipped = parse_applicant_records(['{"name":"Alice","age":25}'])
        self.assertEqual(parsed, [])
        self.assertEqual(len(skipped), 1)


if __name__ == "__main__":
    unittest.main()