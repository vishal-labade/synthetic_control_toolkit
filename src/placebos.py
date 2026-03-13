from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np
import pandas as pd

from src.fit import fit_synthetic_control, build_synthetic_series


@dataclass
class PlaceboResult:
    placebo_unit: str
    success: bool
    pre_rmspe: float
    post_rmspe: float
    rmspe_ratio: float
    avg_post_effect: float
    cumulative_post_effect: float
    pct_lift_post: float


def rmspe(actual: np.ndarray, predicted: np.ndarray) -> float:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    return float(np.sqrt(np.mean((actual - predicted) ** 2)))


def _prepare_placebo_matrices(
    panel: pd.DataFrame,
    treated_unit: str,
    donor_units: list[str],
    pre_start: pd.Timestamp,
    pre_end: pd.Timestamp,
    post_start: pd.Timestamp,
    post_end: pd.Timestamp,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[str], pd.DatetimeIndex]:
    required_units = [treated_unit] + donor_units
    sub = panel[required_units].copy()

    pre_mask = (sub.index >= pre_start) & (sub.index <= pre_end)
    post_mask = (sub.index >= post_start) & (sub.index <= post_end)

    pre_panel = sub.loc[pre_mask]
    post_panel = sub.loc[post_mask]

    y_pre_treated = pre_panel[treated_unit].to_numpy(dtype=float)
    x_pre_donors = pre_panel[donor_units].to_numpy(dtype=float)

    y_post_treated = post_panel[treated_unit].to_numpy(dtype=float)
    x_post_donors = post_panel[donor_units].to_numpy(dtype=float)

    x_all_donors = sub[donor_units].to_numpy(dtype=float)

    return (
        y_pre_treated,
        x_pre_donors,
        y_post_treated,
        x_post_donors,
        x_all_donors,
        donor_units,
        sub.index,
    )


def run_placebo_tests(
    config: dict,
    df: pd.DataFrame,
) -> pd.DataFrame:
    unit_col = config["unit_column"]
    date_col = config["date_column"]
    outcome_col = config["outcome_column"]

    treated_unit_real = config["treated_unit"]
    donor_units_real = list(config["donor_units"])

    pre_start = pd.Timestamp(config["pre_period"]["start"])
    pre_end = pd.Timestamp(config["pre_period"]["end"])
    post_start = pd.Timestamp(config["post_period"]["start"])
    post_end = pd.Timestamp(config["post_period"]["end"])

    analysis_units = [treated_unit_real] + donor_units_real

    work = df[
        (df[unit_col].isin(analysis_units)) &
        (df[date_col] >= pre_start) &
        (df[date_col] <= post_end)
    ][[unit_col, date_col, outcome_col]].copy()

    panel = work.pivot(index=date_col, columns=unit_col, values=outcome_col).sort_index()

    results: List[PlaceboResult] = []

    for placebo_unit in donor_units_real:
        placebo_donors = [u for u in analysis_units if u != placebo_unit]

        try:
            (
                y_pre_treated,
                x_pre_donors,
                y_post_treated,
                _x_post_donors,
                x_all_donors,
                donor_units_used,
                _all_dates,
            ) = _prepare_placebo_matrices(
                panel=panel,
                treated_unit=placebo_unit,
                donor_units=placebo_donors,
                pre_start=pre_start,
                pre_end=pre_end,
                post_start=post_start,
                post_end=post_end,
            )

            fit_result = fit_synthetic_control(
                y_pre_treated=y_pre_treated,
                x_pre_donors=x_pre_donors,
            )

            if not fit_result.success:
                results.append(
                    PlaceboResult(
                        placebo_unit=placebo_unit,
                        success=False,
                        pre_rmspe=np.nan,
                        post_rmspe=np.nan,
                        rmspe_ratio=np.nan,
                        avg_post_effect=np.nan,
                        cumulative_post_effect=np.nan,
                        pct_lift_post=np.nan,
                    )
                )
                continue

            synthetic_all = build_synthetic_series(x_all_donors, fit_result.weights)

            pre_n = len(y_pre_treated)
            post_n = len(y_post_treated)

            actual_all = panel[placebo_unit].to_numpy(dtype=float)
            actual_pre = actual_all[:pre_n]
            actual_post = actual_all[pre_n:pre_n + post_n]

            synthetic_pre = synthetic_all[:pre_n]
            synthetic_post = synthetic_all[pre_n:pre_n + post_n]

            effect_post = actual_post - synthetic_post

            pre_r = rmspe(actual_pre, synthetic_pre)
            post_r = rmspe(actual_post, synthetic_post)
            ratio = float(post_r / pre_r) if pre_r > 0 else np.nan
            avg_effect = float(np.mean(effect_post))
            cum_effect = float(np.sum(effect_post))
            pct_lift = float(np.sum(effect_post) / np.sum(synthetic_post) * 100.0)

            results.append(
                PlaceboResult(
                    placebo_unit=placebo_unit,
                    success=True,
                    pre_rmspe=pre_r,
                    post_rmspe=post_r,
                    rmspe_ratio=ratio,
                    avg_post_effect=avg_effect,
                    cumulative_post_effect=cum_effect,
                    pct_lift_post=pct_lift,
                )
            )

        except Exception:
            results.append(
                PlaceboResult(
                    placebo_unit=placebo_unit,
                    success=False,
                    pre_rmspe=np.nan,
                    post_rmspe=np.nan,
                    rmspe_ratio=np.nan,
                    avg_post_effect=np.nan,
                    cumulative_post_effect=np.nan,
                    pct_lift_post=np.nan,
                )
            )

    return pd.DataFrame([r.__dict__ for r in results])