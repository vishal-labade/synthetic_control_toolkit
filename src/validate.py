from __future__ import annotations

import pandas as pd


def validate_experiment_config(config: dict, df: pd.DataFrame) -> None:
    unit_col = config["unit_column"]
    date_col = config["date_column"]
    outcome_col = config["outcome_column"]

    treated_unit = config["treated_unit"]
    donor_units = config["donor_units"]

    pre_start = pd.Timestamp(config["pre_period"]["start"])
    pre_end = pd.Timestamp(config["pre_period"]["end"])
    post_start = pd.Timestamp(config["post_period"]["start"])
    post_end = pd.Timestamp(config["post_period"]["end"])

    required_cols = {unit_col, date_col, outcome_col}
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")

    if treated_unit in donor_units:
        raise ValueError("Treated unit cannot also appear in donor_units.")

    units_present = set(df[unit_col].unique())
    if treated_unit not in units_present:
        raise ValueError(f"Treated unit '{treated_unit}' not found in data.")

    missing_donors = [d for d in donor_units if d not in units_present]
    if missing_donors:
        raise ValueError(f"Donor units missing from data: {missing_donors}")

    if not (pre_start <= pre_end < post_start <= post_end):
        raise ValueError("Invalid pre/post period ordering.")

    df_window = df[
        (df[date_col] >= pre_start) &
        (df[date_col] <= post_end) &
        (df[unit_col].isin([treated_unit] + donor_units))
    ].copy()

    if df_window.empty:
        raise ValueError("No data found for selected units and date window.")

    if df_window[outcome_col].isna().any():
        raise ValueError("Outcome column contains missing values in analysis window.")

    treated_pre = df_window[
        (df_window[unit_col] == treated_unit) &
        (df_window[date_col] >= pre_start) &
        (df_window[date_col] <= pre_end)
    ]
    if len(treated_pre) < 10:
        raise ValueError("Not enough pre-period observations for treated unit.")