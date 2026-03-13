from __future__ import annotations

import numpy as np
import pandas as pd


def effective_num_donors(weights: np.ndarray) -> float:
    w = np.asarray(weights, dtype=float)
    denom = np.sum(w ** 2)
    if denom <= 0:
        return float("nan")
    return float(1.0 / denom)


def donor_concentration_metrics(donor_units: list[str], weights: np.ndarray) -> dict:
    w = np.asarray(weights, dtype=float)
    top_idx = int(np.argmax(w))
    return {
        "max_weight": float(np.max(w)),
        "top_donor_unit": donor_units[top_idx],
        "top_donor_weight": float(w[top_idx]),
        "effective_num_donors": effective_num_donors(w),
    }


def treated_vs_placebos(
    treated_summary: dict,
    placebo_df: pd.DataFrame,
) -> dict:
    placebo_ok = placebo_df[placebo_df["success"] == True].copy()
    if placebo_ok.empty:
        return {
            "n_successful_placebos": 0,
            "treated_rmspe_ratio_rank": None,
            "treated_abs_cum_effect_rank": None,
            "placebo_mean_rmspe_ratio": None,
            "placebo_median_rmspe_ratio": None,
            "share_placebos_ge_treated_abs_cum_effect": None,
        }

    treated_ratio = treated_summary.get("rmspe_ratio")
    treated_abs_cum = abs(float(treated_summary.get("cumulative_post_effect", np.nan)))

    placebo_ratios = placebo_ok["rmspe_ratio"].dropna().to_numpy(dtype=float)
    placebo_abs_cum = placebo_ok["cumulative_post_effect"].abs().dropna().to_numpy(dtype=float)

    ratio_rank = None
    if len(placebo_ratios) > 0 and treated_ratio is not None:
        ratio_rank = int(1 + np.sum(placebo_ratios > treated_ratio))

    abs_cum_rank = None
    share_ge = None
    if len(placebo_abs_cum) > 0:
        abs_cum_rank = int(1 + np.sum(placebo_abs_cum > treated_abs_cum))
        share_ge = float(np.mean(placebo_abs_cum >= treated_abs_cum))

    return {
        "n_successful_placebos": int(len(placebo_ok)),
        "treated_rmspe_ratio_rank": ratio_rank,
        "treated_abs_cum_effect_rank": abs_cum_rank,
        "placebo_mean_rmspe_ratio": float(np.mean(placebo_ratios)) if len(placebo_ratios) > 0 else None,
        "placebo_median_rmspe_ratio": float(np.median(placebo_ratios)) if len(placebo_ratios) > 0 else None,
        "share_placebos_ge_treated_abs_cum_effect": share_ge,
    }


def build_diagnostics(
    donor_units: list[str],
    weights: np.ndarray,
    treated_summary: dict,
    placebo_df: pd.DataFrame | None = None,
) -> dict:
    diag = {}
    diag.update(donor_concentration_metrics(donor_units, weights))

    if placebo_df is not None and not placebo_df.empty:
        diag.update(treated_vs_placebos(treated_summary, placebo_df))
    else:
        diag.update(
            {
                "n_successful_placebos": 0,
                "treated_rmspe_ratio_rank": None,
                "treated_abs_cum_effect_rank": None,
                "placebo_mean_rmspe_ratio": None,
                "placebo_median_rmspe_ratio": None,
                "share_placebos_ge_treated_abs_cum_effect": None,
            }
        )

    return diag