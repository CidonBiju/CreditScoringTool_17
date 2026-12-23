import json
import unittest

from ingestion.applicant_storage import serialize_applicant
from ingestion.credit_applicant import CreditApplicant


class TestUSM105SymbolicExecution(unittest.TestCase):
    """US-M1-05: Symbolic path test for ID normalization and whitespace collapsing."""

    def test_id_uppercase_and_name_whitespace_constraints(self) -> None:
        app = CreditApplicant(applicant_id="  app-7777  ", name="  Grace   Hopper  ", age=50)
        parsed = json.loads(serialize_applicant(app))
        self.assertEqual(parsed["applicant_id"], "APP-7777")
        self.assertEqual(parsed["name"], "Grace Hopper")


if __name__ == "__main__":
    unittest.main()