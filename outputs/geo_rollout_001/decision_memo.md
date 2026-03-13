# Synthetic Control Decision Memo

## Experiment
geo_rollout_001

## Treated Unit
CA

## Intervention Date
2025-04-06

## Outcome
outcome

## Summary Result
Observed outcome was **4.44%** above the synthetic control on a cumulative post-period basis.
Average post-period effect was **5.668** units per period, corresponding to a cumulative effect of **147.357** units.

## Pre-period Fit
Pre-period RMSPE was **0.873**, which suggests **strong** pre-treatment tracking between the treated unit and synthetic control.
Post-period RMSPE was **6.016**, and the post/pre RMSPE ratio was **6.893**.

## Donor Weight Diagnostics
Top donor: **WA** with weight **0.399**.
Maximum donor weight was **0.399** and the effective number of donors was **3.323**.
Weight concentration risk is assessed as **low**.

## Placebo Evidence
Successful placebo runs: **8**.
Treated cumulative-effect rank among placebos: **1**.
Share of placebo absolute cumulative effects greater than or equal to treated: **0.0**.
Overall placebo evidence is assessed as **strong**.

## Interpretation
The estimated effect is directionally **positive**. Confidence depends on donor validity, pre-period fit quality, and how unusual the treated post-period gap appears relative to placebo reassignment tests.

## Risks / Cautions
- Synthetic control is only credible if donor units were not exposed to the same intervention.
- Results are more fragile when donor weights are highly concentrated.
- Weak pre-period fit reduces confidence in the counterfactual.
- Placebo tests are heuristic robustness checks, not formal randomized inference.

## Recommendation
Treat this result as **directional causal evidence** with **strong fit**, **strong placebo support**, and **low donor concentration risk**. Use alongside domain review and sensitivity checks before making a production decision.
