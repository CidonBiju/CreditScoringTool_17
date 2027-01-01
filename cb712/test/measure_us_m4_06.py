"""Measure affordability-only statements, conditional edges and observed paths."""

import ast
import inspect
import sys
import textwrap
import unittest

from decision.risk_decision import assess_repayment_affordability
from .measure_us_m4_01 import SUITES
from .affordability_trace import EDGES, JUMPS, capture


def independent_count(paths):
    """Use binary edge vectors and XOR elimination to count independent paths."""
    indices = {edge: index for index, edge in enumerate(sorted(EDGES))}
    pivots = {}
    for path in paths:
        vector = sum(1 << indices[edge] for edge in set(path))
        while vector:
            pivot = vector.bit_length()
            if pivot not in pivots:
                pivots[pivot] = vector
                break
            vector ^= pivots[pivot]
    return len(pivots)


def main():
    source, start = inspect.getsourcelines(assess_repayment_affordability)
    tree = ast.parse(textwrap.dedent("".join(source))).body[0]
    statements = {
        start + node.lineno - 1
        for statement in tree.body[1:]
        for node in ast.walk(statement)
        if isinstance(node, ast.stmt)
    }
    print(f"Conditional predicates: {len(JUMPS)}")
    class Results(unittest.TextTestResult):
        def addSubTest(self, test, subtest, error):
            self.subtests_passed += error is None
            self.subtests_failed += error is not None
            super().addSubTest(test, subtest, error)

        subtests_passed = 0
        subtests_failed = 0

    combined_lines, combined_edges = set(), set()
    passed = True
    for technique in SUITES:
        print(f"\n{technique}")
        suite = unittest.defaultTestLoader.loadTestsFromName(
            f"{__package__}.{technique}.test_us_m4_06"
        )
        runner = unittest.TextTestRunner(stream=sys.stdout, resultclass=Results)
        result, lines, paths = capture(lambda: runner.run(suite))
        edges = {edge for path in paths for edge in path}
        combined_lines.update(lines)
        combined_edges.update(edges)
        passed &= result.wasSuccessful()
        print(f"Cases passed/failed (subtests): {result.subtests_passed}/{result.subtests_failed}")
        print(f"Affordability executions: {len(paths)}")
        print(f"Statements: {len(lines & statements)}/{len(statements)}")
        print(f"Branches: {len(edges & EDGES)}/{len(EDGES)}")
        print(f"Missing statement lines: {sorted(statements - lines)}")
        print(f"Missing branch edges: {sorted(EDGES - edges)}")
        if technique == "whitebox.control_flow":
            rank = independent_count(paths)
            print(f"Independent observed paths: {rank}/{len(paths)}")
            passed &= rank == len(JUMPS) + 1
        if technique in ("whitebox.control_flow", "whitebox.concolic"):
            for number, path in enumerate(paths, 1):
                print(f"Path {number}: {path}")

    print(f"\nCombined statements: {len(combined_lines & statements)}/{len(statements)}")
    print(f"Combined branches: {len(combined_edges & EDGES)}/{len(EDGES)}")
    print(f"Combined missing statement lines: {sorted(statements - combined_lines)}")
    print(f"Combined missing branch edges: {sorted(EDGES - combined_edges)}")
    return passed and statements <= combined_lines and EDGES <= combined_edges


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
