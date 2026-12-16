import unittest

from ingestion.applicant_input import validate_personal_info


class TestUSM102SymbolicExecution(unittest.TestCase):
    """US-M1-02: Symbolic path tests for character regex and numeric range constraints."""

    def test_name_and_id_symbolic_constraints(self) -> None:
        # Path constraint: name matches allowed character set and length [2, 100]
        self.assertEqual(validate_personal_info("Liam O'Neill", "APP-2048", 35), [])
        # Path constraint: ID fails regex [A-Z]{2,5}-\d{2,8}
        self.assertIn(
            "Applicant ID must match format like APP-1234.",
            validate_personal_info("Liam O'Neill", "BADID", 35),
        )


if __name__ == "__main__":
    unittest.main()