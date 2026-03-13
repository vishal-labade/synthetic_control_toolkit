from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class PreparedData:
    donor_units: list[str]
    pre_dates: pd.DatetimeIndex
    post_dates: pd.DatetimeIndex
    all_dates: pd.DatetimeIndex
    y_pre_treated: np.ndarray
    x_pre_donors: np.ndarray
    y_post_treated: np.ndarray
    x_post_donors: np.ndarray
    y_all_treated: np.ndarray
    x_all_donors: np.ndarray


def prepare_scm_inputs(config: dict, df: pd.DataFrame) -> PreparedData:
    unit_col = config["unit_column"]
    date_col = config["date_column"]
    outcome_col = config["outcome_column"]

    treated_unit = config["treated_unit"]
    donor_units = config["donor_units"]

    pre_start = pd.Timestamp(config["pre_period"]["start"])
    pre_end = pd.Timestamp(config["pre_period"]["end"])
    post_start = pd.Timestamp(config["post_period"]["start"])
    post_end = pd.Timestamp(config["post_period"]["end"])

    work = df[
        (df[unit_col].isin([treated_unit] + donor_units)) &
        (df[date_col] >= pre_start) &
        (df[date_col] <= post_end)
    ][[unit_col, date_col, outcome_col]].copy()

    panel = work.pivot(index=date_col, columns=unit_col, values=outcome_col).sort_index()

    required_units = [treated_unit] + donor_units
    panel = panel[required_units]

    if panel.isna().any().any():
        raise ValueError("Pivoted panel contains missing values. Clean or impute before fitting.")

    pre_mask = (panel.index >= pre_start) & (panel.index <= pre_end)
    post_mask = (panel.index >= post_start) & (panel.index <= post_end)

    pre_panel = panel.loc[pre_mask]
    post_panel = panel.loc[post_mask]

    return PreparedData(
        donor_units=donor_units,
        pre_dates=pd.DatetimeIndex(pre_panel.index),
        post_dates=pd.DatetimeIndex(post_panel.index),
        all_dates=pd.DatetimeIndex(panel.index),
        y_pre_treated=pre_panel[treated_unit].to_numpy(dtype=float),
        x_pre_donors=pre_panel[donor_units].to_numpy(dtype=float),
        y_post_treated=post_panel[treated_unit].to_numpy(dtype=float),
        x_post_donors=post_panel[donor_units].to_numpy(dtype=float),
        y_all_treated=panel[treated_unit].to_numpy(dtype=float),
        x_all_donors=panel[donor_units].to_numpy(dtype=float),
    )