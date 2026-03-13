from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_treated_vs_synthetic(
    series_df: pd.DataFrame,
    intervention_date: str,
    out_path: str | Path,
    title: str = "Treated vs Synthetic Control",
) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    df = series_df.copy()
    df["date"] = pd.to_datetime(df["date"])

    plt.figure(figsize=(10, 5))
    plt.plot(df["date"], df["actual"], label="Actual")
    plt.plot(df["date"], df["synthetic"], label="Synthetic")
    plt.axvline(pd.Timestamp(intervention_date), linestyle="--")
    plt.title(title)
    plt.xlabel("Date")
    plt.ylabel("Outcome")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_treatment_effect(
    series_df: pd.DataFrame,
    intervention_date: str,
    out_path: str | Path,
    title: str = "Treatment Effect Over Time",
) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    df = series_df.copy()
    df["date"] = pd.to_datetime(df["date"])

    plt.figure(figsize=(10, 5))
    plt.plot(df["date"], df["effect"])
    plt.axvline(pd.Timestamp(intervention_date), linestyle="--")
    plt.axhline(0.0, linestyle=":")
    plt.title(title)
    plt.xlabel("Date")
    plt.ylabel("Actual - Synthetic")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_donor_weights(
    weights_df: pd.DataFrame,
    out_path: str | Path,
    title: str = "Donor Weights",
) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    df = weights_df.sort_values("weight", ascending=False).copy()

    plt.figure(figsize=(8, 5))
    plt.bar(df["donor_unit"], df["weight"])
    plt.title(title)
    plt.xlabel("Donor Unit")
    plt.ylabel("Weight")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_placebo_distribution(
    placebo_df: pd.DataFrame,
    treated_cumulative_effect: float,
    out_path: str | Path,
    title: str = "Placebo Cumulative Effects",
) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    placebo_ok = placebo_df[placebo_df["success"] == True].copy()
    vals = placebo_ok["cumulative_post_effect"].dropna()

    plt.figure(figsize=(8, 5))
    if len(vals) > 0:
        plt.hist(vals, bins=min(12, max(5, len(vals))), alpha=0.8)
    plt.axvline(treated_cumulative_effect, linestyle="--", label="Treated")
    plt.title(title)
    plt.xlabel("Cumulative Post Effect")
    plt.ylabel("Count")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()