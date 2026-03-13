from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


def generate_panel(
    start_date: str = "2024-01-07",
    periods: int = 95,
    freq: str = "W-SUN",
    seed: int = 42,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    donor_units = ["NV", "AZ", "OR", "WA", "TX", "CO", "UT", "NM", "ID"]
    treated_unit = "CA"
    intervention_date = pd.Timestamp("2025-04-06")

    dates = pd.date_range(start=start_date, periods=periods, freq=freq)

    # Shared structure across all units
    common_trend = np.linspace(0, 16, periods)
    seasonality = 5.5 * np.sin(np.arange(periods) * 2 * np.pi / 12)
    macro_shock = rng.normal(0, 1.2, size=periods)

    unit_offsets = {
        "NV": 95,
        "AZ": 102,
        "OR": 108,
        "WA": 112,
        "TX": 110,
        "CO": 100,
        "UT": 92,
        "NM": 88,
        "ID": 90,
    }

    unit_slopes = {
        "NV": 0.95,
        "AZ": 1.00,
        "OR": 1.02,
        "WA": 1.05,
        "TX": 1.03,
        "CO": 0.98,
        "UT": 0.93,
        "NM": 0.90,
        "ID": 0.91,
    }

    donor_series: dict[str, np.ndarray] = {}

    # Generate donor units first
    for unit in donor_units:
        noise = rng.normal(0, 1.8, size=periods)
        local_drift = np.linspace(0, unit_slopes[unit] * 8, periods)

        series = (
            unit_offsets[unit]
            + 0.9 * common_trend
            + seasonality
            + 0.8 * macro_shock
            + local_drift
            + noise
        )

        donor_series[unit] = series

    # Construct CA as a weighted blend of a few donors in the pre-period
    base_ca = (
        0.40 * donor_series["WA"]
        + 0.30 * donor_series["OR"]
        + 0.20 * donor_series["AZ"]
        + 0.10 * donor_series["TX"]
    )

    ca_noise = rng.normal(0, 1.0, size=periods)
    ca_series = base_ca + ca_noise

    # Apply treatment only in post period
    post_mask = dates >= intervention_date
    uplift_pct = 0.06
    treatment_ramp = np.linspace(0.4, 1.2, post_mask.sum())
    ca_series[post_mask] = ca_series[post_mask] * (1.0 + uplift_pct * treatment_ramp)

    rows = []

    for unit in donor_units:
        for dt, y in zip(dates, donor_series[unit]):
            rows.append(
                {
                    "unit_id": unit,
                    "date": dt,
                    "outcome": float(np.round(y, 3)),
                }
            )

    for dt, y in zip(dates, ca_series):
        rows.append(
            {
                "unit_id": treated_unit,
                "date": dt,
                "outcome": float(np.round(y, 3)),
            }
        )

    df = pd.DataFrame(rows).sort_values(["unit_id", "date"]).reset_index(drop=True)
    return df


def main() -> None:
    out_path = Path("data/raw/simulated_geo_panel.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    df = generate_panel()
    df.to_csv(out_path, index=False)

    print(f"Wrote simulated panel to: {out_path}")
    print(df.head())
    print(f"Rows: {len(df):,} | Units: {df['unit_id'].nunique()} | Dates: {df['date'].nunique()}")


if __name__ == "__main__":
    main()