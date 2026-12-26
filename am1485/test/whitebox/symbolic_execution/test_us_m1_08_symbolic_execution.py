import unittest

from ingestion.applicant_storage import parse_applicant_records


class TestUSM108SymbolicExecution(unittest.TestCase):
    """US-M1-08: Symbolic path test for ID normalization during parsing."""

    def test_lowercase_id_is_normalised_to_uppercase(self) -> None:
        parsed, skipped = parse_applicant_records(['{"applicant_id":"  app-777  ","name":"Eve","age":29}'])
        self.assertEqual(skipped, [])
        self.assertEqual(parsed[0].applicant_id, "APP-777")


if __name__ == "__main__":
    unittest.main()