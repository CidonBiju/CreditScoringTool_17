import unittest

from ingestion.applicant_storage import parse_applicant_records


class TestUSM108Mutation(unittest.TestCase):
    """US-M1-08: Mutation tests for tuple return shape and skip logging."""

    def test_kills_skip_log_and_return_tuple_mutants(self) -> None:
        parsed, skipped = parse_applicant_records(['{"applicant_id":""}'])
        self.assertEqual(parsed, [])
        self.assertTrue(any("applicant_id" in msg for msg in skipped))


if __name__ == "__main__":
    unittest.main()