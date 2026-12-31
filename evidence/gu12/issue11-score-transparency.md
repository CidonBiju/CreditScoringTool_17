# Score Transparency · Issue #11

[Current scoring results, 31 December 2026](scoring-regression.md) · 207/207 scoring tests and 1,037/1,037 repository tests passed. Earlier runs below are historical snapshots.

The loan officer needs to identify which factors raised or lowered an applicant's score. The function ranks the signed points from a score breakdown. It returns up to three (factor, points) pairs per sign. Negative points with the greatest magnitude come first. Zero contributes to neither list. Equal points keep their original order, including ties at third place.

## Symbolic execution

Take a symbolic breakdown D and one entry (k, x). The tree shows the first iteration. Each accepted entry returns to the iterator with the appropriate list updated. An empty dictionary takes P0 immediately. For a larger dictionary, concatenate the per-entry paths until exhaustion or the first error. At exhaustion, stable sorting and slicing select the first three pairs in each group.

```mermaid
flowchart TD
    D{"D is a dictionary?"} -->|No| P1["P1 · invalid container"]
    D -->|Yes| I{"Another entry?"}
    I -->|No| P0["P0 · sort, slice and return"]
    I -->|Yes| K{"k is a string?"}
    K -->|No| P2["P2 · invalid label type"]
    K -->|Yes| B{"Stripped k has text?"}
    B -->|No| P3["P3 · blank label"]
    B -->|Yes| T{"Exact int or float?"}
    T -->|No| P4["P4 · invalid points type"]
    T -->|Yes| F{"x is a float?"}
    F -->|Yes| V{"x is finite?"}
    V -->|No| P5["P5 · non-finite points"]
    V -->|Yes| S{"x > 0?"}
    F -->|No| S
    S -->|Yes| P6["P6 · append positive"]
    S -->|No| N{"x < 0?"}
    N -->|Yes| P7["P7 · append negative"]
    N -->|No| P8["P8 · omit zero"]
```

| Path | Conditions after preceding guards pass | Witness | Expected and observed outcome |
|---|---|---|---|
| P0 | Dictionary exhausted | Empty dictionary | Two empty lists |
| P1 | D is not a dictionary | Empty list | ValueError identifying the container |
| P2 | k is not a string | Integer key 1, value 4 | ValueError identifying the label |
| P3 | k is a string, stripped length = 0 | Space key, value 4 | Same label error |
| P4 | Type of x is outside {int, float} | Numeric string "4" | ValueError identifying the point type |
| P5 | Float x is non-finite | Positive infinity | ValueError identifying finiteness |
| P6 | Valid x > 0 | 2 and 2.5 | Original pair in the positive list |
| P7 | Valid x ≤ 0 and x < 0 | −2 and −2.5 | Original pair in the negative list |
| P8 | Valid x ≤ 0 and x ≥ 0 | 0 and −0.0 | Both lists empty for a single entry |

## Concolic testing

Start with anchor = 5 and delta = 2.0. Both keys and values pass validation. Delta follows P6, so the positive list is [(anchor, 5), (delta, 2.0)]. Negate delta > 0 while preserving the earlier predicates. A solution is −2.0, which follows P7 and moves delta to the negative list. Next retain delta ≤ 0 and negate delta < 0. The conjunction forces zero. Using −0.0 takes P8 and leaves only anchor. A separate seed with delta = 2.0 keeps the valid float type and label but reverses the finite predicate using positive infinity. It reaches P5 before either list is returned. Both concolic tests check the concrete outcomes.

## Test and coverage record

On 28 November 2026 the two black-box tests at commit `2c51418` each raised `NotImplementedError`. Both passed after implementation. These measurements refer to the working-tree implementation on top of that commit. Python's unittest ran each technique independently. Coverage.py 7.10.7 measured the function body with branch coverage enabled. The percentage is (covered lines + covered branch outcomes) divided by (18 + 14). It does not measure individual short-circuit predicates or every possible loop path.

| Package under gu12.test | Methods passed | Lines | Branch outcomes | Combined |
|---|---:|---:|---:|---:|
| blackbox.equivalence_partitioning | 4/4 | 18/18 | 14/14 | 100% |
| blackbox.boundary_value_analysis | 3/3 | 14/18 | 10/14 | 75% |
| blackbox.random_based | 1/1 | 14/18 | 10/14 | 75% |
| whitebox.control_flow | 2/2 | 18/18 | 14/14 | 100% |
| whitebox.symbolic_execution | 2/2 | 18/18 | 14/14 | 100% |
| whitebox.concolic | 2/2 | 15/18 | 11/14 | 81.25% |

The unweighted mean across the six techniques is 88.54%. The boundary and random cases deliberately exercise valid breakdowns. They do not encounter the four validation errors. The concolic runs reach the non-finite error and omit the other three error exits. Radon 6.0.1 reported cyclomatic complexity 10 for the ranking function. That counts the entry path, the loop, six conditional decisions and two short-circuit boolean operators.

| Test or input | Expected | Actual |
|---|---|---|
| EP, fewer than three for each sign | payment_history +88 alone, then dti −19.25 and utilisation −13.75 in the negative list | Matched exactly |
| EP, four of each sign and a zero | Positive 26, 16, 11 and negative −31, −18, −7 with matching factor names | Both lists matched exactly |
| EP, empty and all-neutral breakdowns | Two empty lists | Both matched |
| EP, malformed inputs | ValueError for invalid dictionary, labels, numeric types and non-finite values | All eight examples raised ValueError |
| BVA, two, three and four factors per sign | Retain two, three and three respectively in impact order | All three subcases matched |
| BVA, neighbours of zero | Keep the smallest non-zero floats of either sign, omit both signed zeros | Matched exactly |
| BVA, tied third and fourth | Earlier factor wins on both signs | Both matched |
| Random-based, seed 11 | For 100 breakdowns, match the independently calculated number of stronger rivals, with earlier tied entries first | All 100 matched |
| Control flow, zero and multiple iterations | Empty result for no entries, correct signed lists for mixed input, original mapping order and values preserved | All assertions passed |
| Control flow, invalid entries | Correct errors for invalid container and entries, including errors after an accepted prefix | All error messages matched |
| Symbolic, invalid leaves and valid sign paths | P1–P5 error messages and P0/P6–P8 rankings in the tree above | Both methods passed |
| Concolic, sign and finiteness reversals | P6 → P7 → P8 and P6 → P5 as derived above | Both methods passed |

### Acceptance and demonstration

For payment consistency 90, DTI 60 and utilisation 60, the test run passed the score breakdown from `apply_weighting_profile()` directly into `rank_score_factors()`.

| Profile | Score | Positive | Negative, strongest first |
|---|---:|---|---|
| Conservative | 630 | payment_history +88 | dti −19.25, utilisation −13.75 |
| High Risk | 685 | payment_history +132 | dti −13.75, utilisation −8.25 |

Both backend results matched the expected names and signed points exactly. Running `python main.py` printed `The main menu is not implemented yet (US-M1-09).` Once the menu is connected, select this applicant and verify the displayed results for both profiles. Record what the officer actually sees before closing the issue.

### Reproduce from the repository root

Run with the project Python interpreter in PyCharm. Coverage measurement needs coverage.py 7.10.7, and the optional complexity measurement uses Radon 6.0.1. The application and tests use the Python standard library.

```sh
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -v
python -m radon cc -s scoring/credit_scoring.py
```

Both discovery commands found and passed 29 tests on the Mac, including all 14 methods for #11. The Charles Wilson lab-machine run and team video are pending. To reproduce the table below the test and coverage heading, run each technique separately with a fresh coverage run.

```sh
for technique in blackbox.equivalence_partitioning blackbox.boundary_value_analysis blackbox.random_based whitebox.control_flow whitebox.symbolic_execution whitebox.concolic
do
    python -m coverage run --branch --source=scoring -m unittest -v "gu12.test.$technique.test_score_transparency" || break
    python -m coverage json -o coverage-report.json || break
    python -c 'import json; print(json.load(open("coverage-report.json"))["files"]["scoring/credit_scoring.py"]["functions"]["rank_score_factors"]["summary"])'
done
```
