# US-M4-09 symbolic execution

The test enumerates all 16 combinations of four decisions, two reason states and two term states. An invalid decision represents any unrecognised value. A valid reason list contains at least one item and every item is non-blank text.

```mermaid
flowchart TD
    D{"Recognised decision?"} -->|No| E1["ValueError · 4 cases"]
    D -->|Yes| R{"Valid reasons?"}
    R -->|No| E2["ValueError · 6 cases"]
    R -->|Yes| C{"Decision"}
    C -->|REJECT| J["No offer · 2 cases"]
    C -->|REFER| F["Manual review · 2 cases"]
    C -->|APPROVE| T{"Valid terms?"}
    T -->|No| E3["ValueError · 1 case"]
    T -->|Yes| A["Show terms · 1 case"]
```

The valid witness uses GBP 1, 0% and one month. The invalid witness uses an empty dictionary. Both witnesses lead to the same output for a given rejection or referral because those paths never read the terms. The control flow tests split invalid terms into individual failing predicates.
