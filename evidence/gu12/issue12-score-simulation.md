# Score Simulation · US-M3-02

[Issue #12](https://github.com/CidonBiju/CreditScoringTool_17/issues/12) · Sprint 3 · gu12

## Applicant check

Call [simulate_card_payoff](../../scoring/credit_scoring.py) with the current
applicant and a unique open credit card ID. Show the current score, projected
score and signed difference. Handle ValueError by explaining the invalid
selection or missing scoring data. Do not save the projection as a payment
or append a score to history.

The [demo](../../gu12/demo_score_simulation.py) uses two fictional cards.
The £3,000 income, £1,200 housing, £570 loans and £30 minimum give 60% DTI.
Payment consistency is 90. Both limits stay available after payoff.
The model stores one monthly minimum. A partial payoff scales it by
remaining debt / original debt and rounds to pennies. Zero reported minimum
retains the metrics module's 3% fallback on outstanding debt. This estimate
does not model individual lenders' billing rules.

| Selection | Debt left | Minimum | Utilisation | Conservative score | Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | £600 | £30 | 60% | 630 | 0 |
| Pay A (£400 of £600 limit) | £200 | £10 | 20% | 686 | +56 |
| Pay B (£200 of £400 limit) | £400 | £20 | 40% | 658 | +28 |

Each scenario starts from the original file. Both scores use #18, including
#14 rounding and the #17 cap. A separate one-card case moves from 630 to
714. On a missed-payment file, the improvement from 553 stops at 599.

## Test results

Python 3.12.5 and unittest on macOS. At commit 138c27f, the ten initial
methods produced 35 NotImplementedError reports including subtests because
the original function was a stub. After implementation, 27/27 story methods,
198/198 gu12 methods and 1,023/1,023 repository methods passed. Counts overlap.
Each row below corresponds to one method in source order. Matched means the
observed values or exceptions agreed with every assertion in that row.

| Test | Input or check | Expected | Actual |
| --- | --- | --- | --- |
| [EP 1](../../gu12/test/blackbox/equivalence_partitioning/test_score_simulation.py) | Single C1 with spaces and case variation | 630 → 714 (+84) twice, original intact | Matched, pass |
| [EP 2](../../gu12/test/blackbox/equivalence_partitioning/test_score_simulation.py) | Select A then B separately | 630 → 686 (+56) and 630 → 658 (+28) | Matched, pass |
| [EP 3](../../gu12/test/blackbox/equivalence_partitioning/test_score_simulation.py) | Already paid and capped | 714 → 714 and 599 → 599 | Matched, pass |
| [EP 4](../../gu12/test/blackbox/equivalence_partitioning/test_score_simulation.py) | Bad request or ambiguous ID | ValueError for each | Matched, pass |
| [EP 5](../../gu12/test/blackbox/equivalence_partitioning/test_score_simulation.py) | Ineligible or malformed account | ValueError for each | Matched, pass |
| [EP 6](../../gu12/test/blackbox/equivalence_partitioning/test_score_simulation.py) | Missing inputs or inconsistent debt | ValueError, no mutation | Matched, pass |
| [BVA 1](../../gu12/test/blackbox/boundary_value_analysis/test_score_simulation.py) | £0, £0.01, £1 with no reported minimum | 714 → 714 in all three cases | Matched, pass |
| [BVA 2](../../gu12/test/blackbox/boundary_value_analysis/test_score_simulation.py) | £999.99, £1,000, £1,000.01, £1,200 | 575 → 714 (+139) | Matched, pass |
| [BVA 3](../../gu12/test/blackbox/boundary_value_analysis/test_score_simulation.py) | Negative amount, zero limit or £0.01 short | ValueError for each | Matched, pass |
| [BVA 4](../../gu12/test/blackbox/boundary_value_analysis/test_score_simulation.py) | £600 debt, zero reported minimum | 631 → 714 (+83) | Matched, pass |
| [BVA 5](../../gu12/test/blackbox/boundary_value_analysis/test_score_simulation.py) | Blank, zero, one and two matching IDs | Only one match succeeds, change 0 | Matched, pass |
| [Random 1](../../gu12/test/blackbox/random_based/test_score_simulation.py) | Seed 1201, 100 balances | All current scores match formula, final 714 | Matched, pass |
| [Random 2](../../gu12/test/blackbox/random_based/test_score_simulation.py) | Seed 1202, 20 shuffles and invalid selections | Gain A > B, Z unchanged, invalid choices rejected | Matched, pass |
| [Control 1](../../gu12/test/whitebox/control_flow/test_score_simulation.py) | Early selection exits | ValueError, zero scorer calls | Matched, pass |
| [Control 2](../../gu12/test/whitebox/control_flow/test_score_simulation.py) | Inconsistent debt or boolean minimum | ValueError before division | Matched, pass |
| [Control 3](../../gu12/test/whitebox/control_flow/test_score_simulation.py) | Second card £399.99, £31 minimum | Two calls, £200.01 left, £10.33 minimum | Matched, pass |
| [Control 4](../../gu12/test/whitebox/control_flow/test_score_simulation.py) | Zero balance | One call, change 0 | Matched, pass |
| [Symbolic 1](../../gu12/test/whitebox/symbolic_execution/test_score_simulation.py) | P1–P5 lookup | Six rejections with expected reasons | Matched, pass |
| [Symbolic 2](../../gu12/test/whitebox/symbolic_execution/test_score_simulation.py) | P6–P8 prerequisites | Three rejections with expected reasons | Matched, pass |
| [Symbolic 3](../../gu12/test/whitebox/symbolic_execution/test_score_simulation.py) | P9–P11 valid cases | Changes 0, +84, +56 | Matched, pass |
| [Concolic 1](../../gu12/test/whitebox/concolic/test_score_simulation.py) | C1 seed and nine negations | Gain 84 then nine expected rejections | Matched, pass |
| [Concolic 2](../../gu12/test/whitebox/concolic/test_score_simulation.py) | Toggle target balance and restore | Changes +56, 0, +56 | Matched, pass |
| [Integration 1](../../gu12/test/integration/test_score_simulation.py) | Reload and compare with separately paid file | Gain 56, identical object state and file bytes | Matched, pass |
| [Integration 2](../../gu12/test/integration/test_score_simulation.py) | Missed payment, £1,000 balance | 553 → 599 (+46) | Matched, pass |
| [Integration 3](../../gu12/test/integration/test_score_simulation.py) | Zero income and zero balance | Debt-to-income error | Matched, pass |
| [Integration 4](../../gu12/test/integration/test_score_simulation.py) | Run applicant demo in subprocess | Gains 56 and 28, original £600 and £30 | Matched, pass |
| [Integration 5](../../gu12/test/integration/test_score_simulation.py) | Reload and try invalid and paid cards | Four rejections, one zero change, file intact | Matched, pass |

The independent random oracle fixes DTI at 60 and consistency at 90 before
payoff. For a £1,000 limit and balance b in whole pounds from 30 to 1,200,
the score is round(712.5 − 11 × min(b, 1000) / 80). Fractions preserve ties.
After full repayment DTI is 59 and utilisation is zero.

## Manual symbolic execution

Follow the checks in order, keeping earlier successful conditions when
negating the next one. For the account loop, let n count normalised matches.
The four amount checks apply to balance b, limit L, total T and minimum M.
The table summarises representative paths through the loops. P10 and P11
share a control path and differ in the arithmetic outcome. The executable
tests replay the witnesses. The symbolic tree is outstanding.

| Path | Additional condition | Concrete witness | Outcome |
| --- | --- | --- | --- |
| P1 | Invalid applicant or accounts container | None | Reject applicant |
| P2 | ID is not text or trims to empty | Space | Reject ID |
| P3 | Row is not a dictionary or ID is not text | Empty dictionary | Reject row |
| P4a, P4b | n = 0 or n > 1 | X absent, or A and a | Reject selection |
| P5 | n = 1 but wrong type or status | Closed C1 | Reject card |
| P6 | Any invalid, non-finite or negative amount | M = −0.01 | Reject amount |
| P7 | L = 0 or b > T | b = 600, T = 599.99 | Reject debt or limit |
| P8 | Current score unavailable | Empty payment history | Propagate #18 error |
| P9 | Current score available and b = 0 | T = b = 0 | Return 714 twice, skip division |
| P10 | 0 < b = T | T = 600 | Remaining debt and minimum zero, +84 |
| P11 | 0 < b < T | b = 400, T = 600 | Remaining debt 200, minimum 10, +56 |

## Manual concolic replay

Start with valid C1, b = T = 600, L = 1000, M = 30. Observe +84.
Keep the successful prefix and change one input at a time. A blank ID
negates the request check and C2 makes n zero. Starting again from C1,
replace the stored ID with None, change the type to loan, close the card,
set L to zero, set b to −1 or set b to 600.01. Each revision reaches its
own rejection. Replacing the list with None tests the first guard.
The second seed keeps T = 600 and varies b from 400 to 0 and back. This
isolates the positive-balance branch, with observed changes +56, 0, +56.
These are manually derived inputs replayed by unittest. No solver was used.

## Coverage and reproduction

Separate coverage.py 7.10.7 runs with branch measurement. Percentages use
executed statements plus branch outcomes divided by 56 for this function.
The unweighted mean for the six prescribed techniques is 97.62%.
Integration is separate. Radon 6.0.1 measured cyclomatic complexity 19.

| Technique | Methods | Statements | Branch outcomes | Combined |
| --- | ---: | ---: | ---: | ---: |
| Equivalence partitioning | 6 | 34/34 | 22/22 | 100% |
| Boundary value analysis | 5 | 31/34 | 19/22 | 89.29% |
| Random-based | 2 | 33/34 | 21/22 | 96.43% |
| Control flow | 4 | 34/34 | 22/22 | 100% |
| Symbolic execution | 3 | 34/34 | 22/22 | 100% |
| Concolic | 2 | 34/34 | 22/22 | 100% |
| Integration | 5 | 31/34 | 19/22 | 89.29% |

From the extracted project root with Python 3.10+ in PyCharm, run the demo
and tests using the standard library.

```sh
python -m gu12.demo_score_simulation
python -m unittest -v gu12.test.blackbox.equivalence_partitioning.test_score_simulation
python -m unittest -v gu12.test.blackbox.boundary_value_analysis.test_score_simulation
python -m unittest -v gu12.test.blackbox.random_based.test_score_simulation
python -m unittest -v gu12.test.whitebox.control_flow.test_score_simulation
python -m unittest -v gu12.test.whitebox.symbolic_execution.test_score_simulation
python -m unittest -v gu12.test.whitebox.concolic.test_score_simulation
python -m unittest -v gu12.test.integration.test_score_simulation
python -m unittest discover -s gu12 -t . -p "test_score_simulation.py" -v
python -m unittest discover -s gu12 -t . -v
python -m unittest discover -v
```

For optional measurement in a virtual environment, repeat the last three
commands below for each dotted module above, changing the module in the
coverage run. Each run starts fresh.

```sh
python -m pip install coverage==7.10.7 radon==6.0.1
python -m radon cc -s scoring/credit_scoring.py
python -m coverage run --branch --source=scoring -m unittest gu12.test.whitebox.concolic.test_score_simulation
python -m coverage json -o payoff.json scoring/credit_scoring.py
python -c "import json; print(json.load(open('payoff.json'))['files']['scoring/credit_scoring.py']['functions']['simulate_card_payoff']['summary'])"
```

The shared menu and Charles Wilson lab still need live checks. With the
demo inputs, select each card from the same applicant and compare with the
table above. Reopen the record to confirm both balances and history remain
unchanged.
