from __future__ import annotations

from pathlib import Path


def _fit_quality_label(pre_rmspe: float) -> str:
    if pre_rmspe < 3:
        return "strong"
    if pre_rmspe < 6:
        return "acceptable"
    return "weak"


def _weight_risk_label(max_weight: float, effective_num_donors: float) -> str:
    if max_weight >= 0.75 or effective_num_donors < 1.8:
        return "high"
    if max_weight >= 0.50 or effective_num_donors < 2.5:
        return "moderate"
    return "low"


def _placebo_strength_label(share_placebos_ge: float | None) -> str:
    if share_placebos_ge is None:
        return "not available"
    if share_placebos_ge <= 0.10:
        return "strong"
    if share_placebos_ge <= 0.25:
        return "moderate"
    return "weak"


def build_decision_memo_markdown(
    config: dict,
    treated_summary: dict,
    diagnostics: dict,
) -> str:
    experiment_id = config["experiment_id"]
    treated_unit = config["treated_unit"]
    outcome_col = config["outcome_column"]
    intervention_date = config["post_period"]["start"]

    avg_post_effect = treated_summary["avg_post_effect"]
    cumulative_post_effect = treated_summary["cumulative_post_effect"]
    pct_lift_post = treated_summary["pct_lift_post"]
    pre_rmspe = treated_summary["pre_rmspe"]
    post_rmspe = treated_summary["post_rmspe"]
    rmspe_ratio = treated_summary["rmspe_ratio"]

    fit_label = _fit_quality_label(pre_rmspe)
    weight_risk = _weight_risk_label(
        diagnostics["max_weight"],
        diagnostics["effective_num_donors"],
    )
    placebo_strength = _placebo_strength_label(
        diagnostics.get("share_placebos_ge_treated_abs_cum_effect")
    )

    if pct_lift_post > 0:
        direction = "positive"
    elif pct_lift_post < 0:
        direction = "negative"
    else:
        direction = "neutral"

    memo = f"""# Synthetic Control Decision Memo

## Experiment
{experiment_id}

## Treated Unit
{treated_unit}

## Intervention Date
{intervention_date}

## Outcome
{outcome_col}

## Summary Result
Observed outcome was **{pct_lift_post:.2f}%** {'above' if pct_lift_post >= 0 else 'below'} the synthetic control on a cumulative post-period basis.
Average post-period effect was **{avg_post_effect:.3f}** units per period, corresponding to a cumulative effect of **{cumulative_post_effect:.3f}** units.

## Pre-period Fit
Pre-period RMSPE was **{pre_rmspe:.3f}**, which suggests **{fit_label}** pre-treatment tracking between the treated unit and synthetic control.
Post-period RMSPE was **{post_rmspe:.3f}**, and the post/pre RMSPE ratio was **{rmspe_ratio:.3f}**.

## Donor Weight Diagnostics
Top donor: **{diagnostics['top_donor_unit']}** with weight **{diagnostics['top_donor_weight']:.3f}**.
Maximum donor weight was **{diagnostics['max_weight']:.3f}** and the effective number of donors was **{diagnostics['effective_num_donors']:.3f}**.
Weight concentration risk is assessed as **{weight_risk}**.

## Placebo Evidence
Successful placebo runs: **{diagnostics.get('n_successful_placebos', 0)}**.
Treated cumulative-effect rank among placebos: **{diagnostics.get('treated_abs_cum_effect_rank')}**.
Share of placebo absolute cumulative effects greater than or equal to treated: **{diagnostics.get('share_placebos_ge_treated_abs_cum_effect')}**.
Overall placebo evidence is assessed as **{placebo_strength}**.

## Interpretation
The estimated effect is directionally **{direction}**. Confidence depends on donor validity, pre-period fit quality, and how unusual the treated post-period gap appears relative to placebo reassignment tests.

## Risks / Cautions
- Synthetic control is only credible if donor units were not exposed to the same intervention.
- Results are more fragile when donor weights are highly concentrated.
- Weak pre-period fit reduces confidence in the counterfactual.
- Placebo tests are heuristic robustness checks, not formal randomized inference.

## Recommendation
Treat this result as **directional causal evidence** with **{fit_label} fit**, **{placebo_strength} placebo support**, and **{weight_risk} donor concentration risk**. Use alongside domain review and sensitivity checks before making a production decision.
"""
    return memo


def write_decision_memo(
    config: dict,
    treated_summary: dict,
    diagnostics: dict,
    out_path: str | Path,
) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    memo = build_decision_memo_markdown(
        config=config,
        treated_summary=treated_summary,
        diagnostics=diagnostics,
    )

    out_path.write_text(memo, encoding="utf-8")