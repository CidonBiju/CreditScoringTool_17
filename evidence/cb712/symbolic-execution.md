# Module 4 · Symbolic execution

These trees group the concrete solutions in the [symbolic tests](../../cb712/test/whitebox/symbolic_execution) by shared constraints in [risk_decision.py](../../decision/risk_decision.py). Read from top to bottom. Diamonds split the tested inputs into True and False branches. Rounded boxes show calculations or results. Conditions along a path hold together. Each P number links a leaf to its rows below. Multiple rows can reach one leaf. Only the tested domain is shown. The diagrams summarise manual symbolic execution, without claiming exhaustive program coverage.

## US-M4-01 · Risk classification

![Risk classification symbolic paths](us-m4-01/symbolic.png)

[Edit this tree in draw.io](us-m4-01/symbolic.drawio)

S = score, D = debt-to-income %, U = utilisation %, E = severe events. W counts D ≥ 40 and known U ≥ 75.

Valid profiles only. An unknown utilisation adds no warning but prevents Prime. The score and warning checks are grouped by their resulting risk tier.

[test_us_m4_01.py](../../cb712/test/whitebox/symbolic_execution/test_us_m4_01.py) · 10 cases

| Path | Conditions | S, D, U, E | Outcome |
|---|---|---|---|
| P01 | E ≥ 1 | 800, 20, 30, 1 | High Risk |
| P02 | E = 0 → D ≥ 60 | 800, 60, 30, 0 | High Risk |
| P03 | E = 0 → D < 60 → S < 600 | 599, 20, 30, 0 | High Risk |
| P04 | E = 0 → D < 60 → S ≥ 600 → W = 2 | 800, 40, 75, 0 | High Risk |
| P05 | E = 0 → D < 60 → S ≥ 600 → W = 1 → S < 650 | 649, 39, 75, 0 | High Risk |
| P06 | E = 0 → D < 60 → S ≥ 600 → W = 1 → 650 ≤ S < 700 | 650, 40, 30, 0 | Subprime |
| P07 | E = 0 → D < 60 → S ≥ 600 → W = 1 → S ≥ 700 | 700, 40, 30, 0 | Near Prime |
| P08 | E = 0 → D < 60 → S ≥ 600 → W = 0 → S < 700 | 625, 20, 30, 0 | Subprime |
| P09 | E = 0 → D < 60 → S ≥ 600 → W = 0 → S ≥ 700, U unknown | 700, 20, None, 0 | Near Prime |
| P10 | E = 0 → D < 60 → S ≥ 600 → W = 0 → S ≥ 700, U known | 700, 20, 30, 0 | Prime |

## US-M4-02 · Lending input validation

![Lending input validation symbolic paths](us-m4-02/symbolic.png)

[Edit this tree in draw.io](us-m4-02/symbolic.drawio)

S = score, R = request, A = amount, T = months, P = purpose. Failed fields add errors. A non-dictionary ends validation.

The six paths vary one or more fields from a valid £1,000 request for 12 months with purpose Car. Valid scores are integers from 300 to 850. Amount must be positive and finite, term a positive integer and purpose non-blank text. All unmentioned fields pass.

[test_us_m4_02.py](../../cb712/test/whitebox/symbolic_execution/test_us_m4_02.py) · 6 cases

| Path | Conditions | S, A, T, P or S, R | Outcome |
|---|---|---|---|
| P01 | S valid → R is a dictionary → All fields valid | 300, 1000.0, 12, 'Car' | No errors |
| P02 | S valid → R is a dictionary → A = ∞, T = 0 | 750, inf, 0, 'Car' | amount, term |
| P03 | S valid → R is a dictionary → T is float, P blank | 750, 1000.0, 1.0, blank | term, purpose |
| P04 | S valid → R is a dictionary → P is None | 750, 1000.0, 12, None | purpose |
| P05 | S invalid → R is not a dictionary | 299, None | score, request |
| P06 | S invalid → R is a dictionary → A ≤ 0 | '300', -1, 12, 'Car' | score, amount |

## US-M4-03 · Manual review

![Manual review symbolic paths](us-m4-03/symbolic.png)

[Edit this tree in draw.io](us-m4-03/symbolic.drawio)

S = score, C = category, M = metrics, U = utilisation, N = over-limit count. Reasons accumulate. A missing profile ends the checks.

The baseline uses score 750, Prime, a valid loan, a clean profile, utilisation 25% and no over-limit accounts. Each branch shows changes from that baseline. The test checks both the flag and the ordered reasons. A missing key differs from a present key with value None.

[test_us_m4_03.py](../../cb712/test/whitebox/symbolic_execution/test_us_m4_03.py) · 7 cases

| Path | Conditions | Changes from baseline | Outcome |
|---|---|---|---|
| P01 | S = 600 → C = High Risk → M is not a dictionary | 600, High Risk, M=[] | cutoff, high, profile |
| P02 | S absent → C absent, data issues → U key missing | S=None, C=None, issues=[gap], U key absent | score, category, issues, missing utilisation |
| P03 | S = 750 → Thin file → U unknown, N < 0 | Thin file, U=None, N=−1 | thin, unknown utilisation, invalid count |
| P04 | S = 750 → Amount = 0 → N > 0 | Amount=0, N=2 | amount, over limit |
| P05 | S = 750 → Valid loan, normal file → U key missing, N > 0 | U key absent, N=1 | missing utilisation, over limit |
| P06 | S = 750 → Valid loan, normal file → U > 100, N = 0 | U=101 | invalid utilisation |
| P07 | S = 750 → Valid loan, normal file → U = 25, N = 0 | Baseline | No review |

## US-M4-04 · Maximum loan amount

![Maximum loan amount symbolic paths](us-m4-04/symbolic.png)

[Edit this tree in draw.io](us-m4-04/symbolic.drawio)

I = monthly income, D = debt-to-income %, m = adjusted months, K = cap. X = I × m. Each (tier, D) pair tests both thresholds.

For whole pounds, the first income reaching £500 is ceil(500/m). The last income below the cap is floor((K − 1)/m). Test each boundary and its outside neighbour. High Risk and DTI ≥ 60 return zero before this calculation and are outside these symbolic cases. Non-capped amounts are rounded down to pennies.

[test_us_m4_04.py](../../cb712/test/whitebox/symbolic_execution/test_us_m4_04.py) · 24 cases

| Path | Conditions | Tier, I, D | Outcome |
|---|---|---|---|
| P01 | Prime · K = £50,000 → D < 40 · m = 12 → X < 500 | Prime, £41, 0% | £0 |
| P02 | Prime · K = £50,000 → D < 40 · m = 12 → 500 ≤ X < K | Prime, £42, 0% | £504 |
| P02 | Prime · K = £50,000 → D < 40 · m = 12 → 500 ≤ X < K | Prime, £4,166, 0% | £49,992 |
| P03 | Prime · K = £50,000 → D < 40 · m = 12 → X ≥ K | Prime, £4,167, 0% | £50,000 |
| P04 | Prime · K = £50,000 → 40 ≤ D < 60 · m = 6 → X < 500 | Prime, £83, 40% | £0 |
| P05 | Prime · K = £50,000 → 40 ≤ D < 60 · m = 6 → 500 ≤ X < K | Prime, £84, 40% | £504 |
| P05 | Prime · K = £50,000 → 40 ≤ D < 60 · m = 6 → 500 ≤ X < K | Prime, £8,333, 40% | £49,998 |
| P06 | Prime · K = £50,000 → 40 ≤ D < 60 · m = 6 → X ≥ K | Prime, £8,334, 40% | £50,000 |
| P07 | Near Prime · K = £30,000 → D < 40 · m = 8 → X < 500 | Near Prime, £62, 0% | £0 |
| P08 | Near Prime · K = £30,000 → D < 40 · m = 8 → 500 ≤ X < K | Near Prime, £63, 0% | £504 |
| P08 | Near Prime · K = £30,000 → D < 40 · m = 8 → 500 ≤ X < K | Near Prime, £3,749, 0% | £29,992 |
| P09 | Near Prime · K = £30,000 → D < 40 · m = 8 → X ≥ K | Near Prime, £3,750, 0% | £30,000 |
| P10 | Near Prime · K = £30,000 → 40 ≤ D < 60 · m = 4 → X < 500 | Near Prime, £124, 40% | £0 |
| P11 | Near Prime · K = £30,000 → 40 ≤ D < 60 · m = 4 → 500 ≤ X < K | Near Prime, £125, 40% | £500 |
| P11 | Near Prime · K = £30,000 → 40 ≤ D < 60 · m = 4 → 500 ≤ X < K | Near Prime, £7,499, 40% | £29,996 |
| P12 | Near Prime · K = £30,000 → 40 ≤ D < 60 · m = 4 → X ≥ K | Near Prime, £7,500, 40% | £30,000 |
| P13 | Subprime · K = £10,000 → D < 40 · m = 4 → X < 500 | Subprime, £124, 0% | £0 |
| P14 | Subprime · K = £10,000 → D < 40 · m = 4 → 500 ≤ X < K | Subprime, £125, 0% | £500 |
| P14 | Subprime · K = £10,000 → D < 40 · m = 4 → 500 ≤ X < K | Subprime, £2,499, 0% | £9,996 |
| P15 | Subprime · K = £10,000 → D < 40 · m = 4 → X ≥ K | Subprime, £2,500, 0% | £10,000 |
| P16 | Subprime · K = £10,000 → 40 ≤ D < 60 · m = 2 → X < 500 | Subprime, £249, 40% | £0 |
| P17 | Subprime · K = £10,000 → 40 ≤ D < 60 · m = 2 → 500 ≤ X < K | Subprime, £250, 40% | £500 |
| P17 | Subprime · K = £10,000 → 40 ≤ D < 60 · m = 2 → 500 ≤ X < K | Subprime, £4,999, 40% | £9,998 |
| P18 | Subprime · K = £10,000 → 40 ≤ D < 60 · m = 2 → X ≥ K | Subprime, £5,000, 40% | £10,000 |

## US-M4-05 · Recommended interest rate

![Recommended interest rate symbolic paths](us-m4-05/symbolic.png)

[Edit this tree in draw.io](us-m4-05/symbolic.drawio)

A = amount in pounds, T = whole months. Each leaf gives annual rates for T ≤ 36, 37–60 and T > 60, in that order.

The base rates are 5%, 8%, 13% and 20%. Add 0, 0.50 or 1.00 percentage points for amount, then 0, 0.75 or 1.50 for term. The tests take the smallest positive penny and month in each interval. The High Risk rate is indicative only.

[test_us_m4_05.py](../../cb712/test/whitebox/symbolic_execution/test_us_m4_05.py) · 36 cases

| Path | Conditions | Tier, A, T | Outcome |
|---|---|---|---|
| P01 | Prime → A < 10,000 → T ≤ 36 | Prime, £0.01, 1 | 5% |
| P01 | Prime → A < 10,000 → 37 ≤ T ≤ 60 | Prime, £0.01, 37 | 5.75% |
| P01 | Prime → A < 10,000 → T > 60 | Prime, £0.01, 61 | 6.5% |
| P02 | Prime → 10,000 ≤ A < 25,000 → T ≤ 36 | Prime, £10,000.00, 1 | 5.5% |
| P02 | Prime → 10,000 ≤ A < 25,000 → 37 ≤ T ≤ 60 | Prime, £10,000.00, 37 | 6.25% |
| P02 | Prime → 10,000 ≤ A < 25,000 → T > 60 | Prime, £10,000.00, 61 | 7% |
| P03 | Prime → A ≥ 25,000 → T ≤ 36 | Prime, £25,000.00, 1 | 6% |
| P03 | Prime → A ≥ 25,000 → 37 ≤ T ≤ 60 | Prime, £25,000.00, 37 | 6.75% |
| P03 | Prime → A ≥ 25,000 → T > 60 | Prime, £25,000.00, 61 | 7.5% |
| P04 | Near Prime → A < 10,000 → T ≤ 36 | Near Prime, £0.01, 1 | 8% |
| P04 | Near Prime → A < 10,000 → 37 ≤ T ≤ 60 | Near Prime, £0.01, 37 | 8.75% |
| P04 | Near Prime → A < 10,000 → T > 60 | Near Prime, £0.01, 61 | 9.5% |
| P05 | Near Prime → 10,000 ≤ A < 25,000 → T ≤ 36 | Near Prime, £10,000.00, 1 | 8.5% |
| P05 | Near Prime → 10,000 ≤ A < 25,000 → 37 ≤ T ≤ 60 | Near Prime, £10,000.00, 37 | 9.25% |
| P05 | Near Prime → 10,000 ≤ A < 25,000 → T > 60 | Near Prime, £10,000.00, 61 | 10% |
| P06 | Near Prime → A ≥ 25,000 → T ≤ 36 | Near Prime, £25,000.00, 1 | 9% |
| P06 | Near Prime → A ≥ 25,000 → 37 ≤ T ≤ 60 | Near Prime, £25,000.00, 37 | 9.75% |
| P06 | Near Prime → A ≥ 25,000 → T > 60 | Near Prime, £25,000.00, 61 | 10.5% |
| P07 | Subprime → A < 10,000 → T ≤ 36 | Subprime, £0.01, 1 | 13% |
| P07 | Subprime → A < 10,000 → 37 ≤ T ≤ 60 | Subprime, £0.01, 37 | 13.75% |
| P07 | Subprime → A < 10,000 → T > 60 | Subprime, £0.01, 61 | 14.5% |
| P08 | Subprime → 10,000 ≤ A < 25,000 → T ≤ 36 | Subprime, £10,000.00, 1 | 13.5% |
| P08 | Subprime → 10,000 ≤ A < 25,000 → 37 ≤ T ≤ 60 | Subprime, £10,000.00, 37 | 14.25% |
| P08 | Subprime → 10,000 ≤ A < 25,000 → T > 60 | Subprime, £10,000.00, 61 | 15% |
| P09 | Subprime → A ≥ 25,000 → T ≤ 36 | Subprime, £25,000.00, 1 | 14% |
| P09 | Subprime → A ≥ 25,000 → 37 ≤ T ≤ 60 | Subprime, £25,000.00, 37 | 14.75% |
| P09 | Subprime → A ≥ 25,000 → T > 60 | Subprime, £25,000.00, 61 | 15.5% |
| P10 | High Risk → A < 10,000 → T ≤ 36 | High Risk, £0.01, 1 | 20% |
| P10 | High Risk → A < 10,000 → 37 ≤ T ≤ 60 | High Risk, £0.01, 37 | 20.75% |
| P10 | High Risk → A < 10,000 → T > 60 | High Risk, £0.01, 61 | 21.5% |
| P11 | High Risk → 10,000 ≤ A < 25,000 → T ≤ 36 | High Risk, £10,000.00, 1 | 20.5% |
| P11 | High Risk → 10,000 ≤ A < 25,000 → 37 ≤ T ≤ 60 | High Risk, £10,000.00, 37 | 21.25% |
| P11 | High Risk → 10,000 ≤ A < 25,000 → T > 60 | High Risk, £10,000.00, 61 | 22% |
| P12 | High Risk → A ≥ 25,000 → T ≤ 36 | High Risk, £25,000.00, 1 | 21% |
| P12 | High Risk → A ≥ 25,000 → 37 ≤ T ≤ 60 | High Risk, £25,000.00, 37 | 21.75% |
| P12 | High Risk → A ≥ 25,000 → T > 60 | High Risk, £25,000.00, 61 | 22.5% |

## US-M4-06 · Repayment affordability

![Repayment affordability symbolic paths](us-m4-06/symbolic.png)

[Edit this tree in draw.io](us-m4-06/symbolic.drawio)

I = monthly income, C = existing commitments, P = new payment. Q = 100 × (C + P) / I. Only Q below 40 is affordable.

In pence the smallest payment reaching threshold k is ceil(kI/100) − C. Each income pair tests that payment and one penny less for k = 40, 60 and 100. Two additional cases start with commitments at or above income.

[test_us_m4_06.py](../../cb712/test/whitebox/symbolic_execution/test_us_m4_06.py) · 20 cases

| Path | Conditions | I, C, P in GBP | Outcome |
|---|---|---|---|
| P01 | C ≥ I | 1000.00, 1000.00, 1.00 | Existing debt uses income |
| P01 | C ≥ I | 1000.00, 1001.00, 1.00 | Existing debt uses income |
| P02 | C < I → C + P < I → Q < 40 | 1000.00, 0.00, 399.99 | Affordable |
| P02 | C < I → C + P < I → Q < 40 | 1234.57, 123.45, 370.37 | Affordable |
| P02 | C < I → C + P < I → Q < 40 | 2500.00, 500.00, 499.99 | Affordable |
| P03 | C < I → C + P < I → 40 ≤ Q < 60 | 1000.00, 0.00, 400.00 | Unaffordable · ≥40% |
| P03 | C < I → C + P < I → 40 ≤ Q < 60 | 1000.00, 0.00, 599.99 | Unaffordable · ≥40% |
| P03 | C < I → C + P < I → 40 ≤ Q < 60 | 1234.57, 123.45, 370.38 | Unaffordable · ≥40% |
| P03 | C < I → C + P < I → 40 ≤ Q < 60 | 1234.57, 123.45, 617.29 | Unaffordable · ≥40% |
| P03 | C < I → C + P < I → 40 ≤ Q < 60 | 2500.00, 500.00, 500.00 | Unaffordable · ≥40% |
| P03 | C < I → C + P < I → 40 ≤ Q < 60 | 2500.00, 500.00, 999.99 | Unaffordable · ≥40% |
| P04 | C < I → C + P < I → Q ≥ 60 | 1000.00, 0.00, 600.00 | Unaffordable · ≥60% |
| P04 | C < I → C + P < I → Q ≥ 60 | 1000.00, 0.00, 999.99 | Unaffordable · ≥60% |
| P04 | C < I → C + P < I → Q ≥ 60 | 1234.57, 123.45, 617.30 | Unaffordable · ≥60% |
| P04 | C < I → C + P < I → Q ≥ 60 | 1234.57, 123.45, 1111.11 | Unaffordable · ≥60% |
| P04 | C < I → C + P < I → Q ≥ 60 | 2500.00, 500.00, 1000.00 | Unaffordable · ≥60% |
| P04 | C < I → C + P < I → Q ≥ 60 | 2500.00, 500.00, 1999.99 | Unaffordable · ≥60% |
| P05 | C < I → C + P ≥ I | 1000.00, 0.00, 1000.00 | No income left |
| P05 | C < I → C + P ≥ I | 1234.57, 123.45, 1111.12 | No income left |
| P05 | C < I → C + P ≥ I | 2500.00, 500.00, 2000.00 | No income left |

## US-M4-07 · Loan request suitability

![Loan request suitability symbolic paths](us-m4-07/symbolic.png)

[Edit this tree in draw.io](us-m4-07/symbolic.drawio)

R = request, L = borrowing limit, I = income. For Near Prime at 10% DTI in these tests, L = 8I. The payment is affordable.

In pence the first eligible income is ceil(R/8). Each request tests this income and one penny below it. The symbolic suite fixes affordability to true and uses positive, uncapped limits. Zero limits and unaffordable payments are outside this slice.

[test_us_m4_07.py](../../cb712/test/whitebox/symbolic_execution/test_us_m4_07.py) · 8 cases

| Path | Conditions | R, I, L | Outcome |
|---|---|---|---|
| P01 | R = £8,000.00 → 8I < R | £8,000.00, £999.99, £7,999.92 | Suggest L and reassess |
| P02 | R = £8,000.00 → 8I ≥ R | £8,000.00, £1,000.00, £8,000.00 | Suitable |
| P03 | R = £8,000.01 → 8I < R | £8,000.01, £1,000.00, £8,000.00 | Suggest L and reassess |
| P04 | R = £8,000.01 → 8I ≥ R | £8,000.01, £1,000.01, £8,000.08 | Suitable |
| P05 | R = £9,999.99 → 8I < R | £9,999.99, £1,249.99, £9,999.92 | Suggest L and reassess |
| P06 | R = £9,999.99 → 8I ≥ R | £9,999.99, £1,250.00, £10,000.00 | Suitable |
| P07 | R = £24,000.00 → 8I < R | £24,000.00, £2,999.99, £23,999.92 | Suggest L and reassess |
| P08 | R = £24,000.00 → 8I ≥ R | £24,000.00, £3,000.00, £24,000.00 | Suitable |

## US-M4-08 · Final lending decision

![Final lending decision symbolic paths](us-m4-08/symbolic.png)

[Edit this tree in draw.io](us-m4-08/symbolic.drawio)

R = review required, H = High Risk, A = affordable, S = suitable. Unchecked flags can take either value.

The tests enumerate all 16 Boolean assignments using Near Prime when H is false. The review flag agrees with the presence of reasons. Review takes precedence over the other flags.

[test_us_m4_08.py](../../cb712/test/whitebox/symbolic_execution/test_us_m4_08.py) · 16 cases

| Path | Conditions | H, R, A, S | Outcome |
|---|---|---|---|
| P01 | R = 0 → H = 0 → A = 1 → S = 1 | 0, 0, 1, 1 | APPROVE |
| P02 | R = 0 → H = 0 → A = 1 → S = 0 | 0, 0, 1, 0 | REJECT |
| P03 | R = 0 → H = 0 → A = 0 | 0, 0, 0, 0 | REJECT |
| P03 | R = 0 → H = 0 → A = 0 | 0, 0, 0, 1 | REJECT |
| P04 | R = 0 → H = 1 | 1, 0, 0, 0 | REFER |
| P04 | R = 0 → H = 1 | 1, 0, 0, 1 | REFER |
| P04 | R = 0 → H = 1 | 1, 0, 1, 0 | REFER |
| P04 | R = 0 → H = 1 | 1, 0, 1, 1 | REFER |
| P05 | R = 1 | 0, 1, 0, 0 | REFER |
| P05 | R = 1 | 0, 1, 0, 1 | REFER |
| P05 | R = 1 | 0, 1, 1, 0 | REFER |
| P05 | R = 1 | 0, 1, 1, 1 | REFER |
| P05 | R = 1 | 1, 1, 0, 0 | REFER |
| P05 | R = 1 | 1, 1, 0, 1 | REFER |
| P05 | R = 1 | 1, 1, 1, 0 | REFER |
| P05 | R = 1 | 1, 1, 1, 1 | REFER |

## US-M4-09 · Decision explanation and offer

![Decision explanation and offer symbolic paths](us-m4-09/symbolic.png)

[Edit this tree in draw.io](us-m4-09/symbolic.drawio)

D = decision, R = non-empty list of non-blank reasons, T = valid terms. Only approval reads the amount, rate and term.

The tests cross four decision values with two reason states and two term states. Valid terms mean £1, 0% and one month in this suite. Invalid terms use an empty dictionary. See also the original [Mermaid tree](us-m4-09/symbolic.md).

[test_us_m4_09.py](../../cb712/test/whitebox/symbolic_execution/test_us_m4_09.py) · 16 cases

| Path | Conditions | D, R valid, T valid | Outcome |
|---|---|---|---|
| P01 | D recognised → R invalid | APPROVE, False, False | ValueError |
| P01 | D recognised → R invalid | APPROVE, False, True | ValueError |
| P01 | D recognised → R invalid | REJECT, False, False | ValueError |
| P01 | D recognised → R invalid | REJECT, False, True | ValueError |
| P01 | D recognised → R invalid | REFER, False, False | ValueError |
| P01 | D recognised → R invalid | REFER, False, True | ValueError |
| P02 | D recognised → R valid → APPROVE → T invalid | APPROVE, True, False | ValueError |
| P03 | D recognised → R valid → APPROVE → T valid | APPROVE, True, True | Show terms |
| P04 | D recognised → R valid → REJECT | REJECT, True, False | No offer |
| P04 | D recognised → R valid → REJECT | REJECT, True, True | No offer |
| P05 | D recognised → R valid → REFER | REFER, True, False | Manual review |
| P05 | D recognised → R valid → REFER | REFER, True, True | Manual review |
| P06 | D unknown | ?, False, False | ValueError |
| P06 | D unknown | ?, False, True | ValueError |
| P06 | D unknown | ?, True, False | ValueError |
| P06 | D unknown | ?, True, True | ValueError |
