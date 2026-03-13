from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.data import load_panel_data
from src.validate import validate_experiment_config
from src.preprocess import prepare_scm_inputs
from src.fit import fit_synthetic_control, build_synthetic_series
from src.placebos import run_placebo_tests
from src.diagnostics import build_diagnostics
from src.plotting import (
    plot_treated_vs_synthetic,
    plot_treatment_effect,
    plot_donor_weights,
    plot_placebo_distribution,
)
from src.reporting import write_decision_memo


def rmspe(actual: np.ndarray, predicted: np.ndarray) -> float:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    return float(np.sqrt(np.mean((actual - predicted) ** 2)))


def load_yaml(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_json(path: str | Path, payload: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run synthetic control experiment.")
    parser.add_argument("--config", required=True, help="Path to experiment YAML config.")
    args = parser.parse_args()

    config = load_yaml(args.config)
    df = load_panel_data(config["data_path"])

    validate_experiment_config(config, df)
    prepared = prepare_scm_inputs(config, df)

    fit_result = fit_synthetic_control(
        y_pre_treated=prepared.y_pre_treated,
        x_pre_donors=prepared.x_pre_donors,
    )

    if not fit_result.success:
        raise RuntimeError(f"Optimization failed: {fit_result.message}")

    weights = fit_result.weights
    synthetic_all = build_synthetic_series(prepared.x_all_donors, weights)
    effect_all = prepared.y_all_treated - synthetic_all

    pre_n = len(prepared.pre_dates)
    post_n = len(prepared.post_dates)

    actual_pre = prepared.y_all_treated[:pre_n]
    synthetic_pre = synthetic_all[:pre_n]

    actual_post = prepared.y_all_treated[pre_n:pre_n + post_n]
    synthetic_post = synthetic_all[pre_n:pre_n + post_n]
    effect_post = actual_post - synthetic_post

    avg_post_effect = float(np.mean(effect_post))
    cumulative_post_effect = float(np.sum(effect_post))
    pct_lift_post = float(np.sum(effect_post) / np.sum(synthetic_post) * 100.0)

    pre_rmspe = rmspe(actual_pre, synthetic_pre)
    post_rmspe = rmspe(actual_post, synthetic_post)
    rmspe_ratio = float(post_rmspe / pre_rmspe) if pre_rmspe > 0 else float("nan")

    period_flags = (["pre"] * pre_n) + (["post"] * post_n)
    series_df = pd.DataFrame(
        {
            "date": prepared.all_dates,
            "actual": prepared.y_all_treated,
            "synthetic": synthetic_all,
            "effect": effect_all,
            "period_flag": period_flags,
        }
    )

    experiment_id = config["experiment_id"]
    output_root = Path(config.get("output_root", "outputs"))
    out_dir = output_root / experiment_id
    out_dir.mkdir(parents=True, exist_ok=True)

    weights_df = pd.DataFrame(
        {
            "experiment_id": experiment_id,
            "treated_unit": config["treated_unit"],
            "donor_unit": prepared.donor_units,
            "weight": weights,
        }
    )

    weights_df.to_csv(out_dir / "weights.csv", index=False)
    series_df.to_csv(out_dir / "series_comparison.csv", index=False)

    treated_summary = {
        "experiment_id": experiment_id,
        "treated_unit": config["treated_unit"],
        "fit_success": fit_result.success,
        "fit_status": fit_result.status,
        "fit_message": fit_result.message,
        "objective_value": fit_result.objective_value,
        "pre_rmspe": pre_rmspe,
        "post_rmspe": post_rmspe,
        "rmspe_ratio": rmspe_ratio,
        "avg_post_effect": avg_post_effect,
        "cumulative_post_effect": cumulative_post_effect,
        "pct_lift_post": pct_lift_post,
        "n_pre_periods": pre_n,
        "n_post_periods": post_n,
    }

    save_json(out_dir / "effect_summary.json", treated_summary)

    placebo_df = pd.DataFrame()
    if config.get("run_placebos", False):
        placebo_df = run_placebo_tests(config, df)
        placebo_df.to_csv(out_dir / "placebo_results.csv", index=False)

    diagnostics = build_diagnostics(
        donor_units=prepared.donor_units,
        weights=weights,
        treated_summary=treated_summary,
        placebo_df=placebo_df if not placebo_df.empty else None,
    )
    save_json(out_dir / "diagnostics.json", diagnostics)

    if config.get("make_plots", True):
        intervention_date = config["post_period"]["start"]

        plot_treated_vs_synthetic(
            series_df=series_df,
            intervention_date=intervention_date,
            out_path=out_dir / "treated_vs_synthetic.png",
        )
        plot_treatment_effect(
            series_df=series_df,
            intervention_date=intervention_date,
            out_path=out_dir / "treatment_effect.png",
        )
        plot_donor_weights(
            weights_df=weights_df,
            out_path=out_dir / "donor_weights.png",
        )

        if not placebo_df.empty:
            plot_placebo_distribution(
                placebo_df=placebo_df,
                treated_cumulative_effect=cumulative_post_effect,
                out_path=out_dir / "placebo_distribution.png",
            )

    write_decision_memo(
        config=config,
        treated_summary=treated_summary,
        diagnostics=diagnostics,
        out_path=out_dir / "decision_memo.md",
    )

    print(f"Saved outputs to: {out_dir}")
    print("\n=== Synthetic Control Summary ===")
    print(f"Experiment ID        : {treated_summary['experiment_id']}")
    print(f"Treated Unit         : {treated_summary['treated_unit']}")
    print(f"Pre RMSPE            : {treated_summary['pre_rmspe']:.4f}")
    print(f"Post RMSPE           : {treated_summary['post_rmspe']:.4f}")
    print(f"RMSPE Ratio          : {treated_summary['rmspe_ratio']:.4f}")
    print(f"Avg Post Effect      : {treated_summary['avg_post_effect']:.4f}")
    print(f"Cumulative Post Eff. : {treated_summary['cumulative_post_effect']:.4f}")
    print(f"Percent Lift Post    : {treated_summary['pct_lift_post']:.2f}%")

    print("\nWeights:")
    for donor, w in zip(prepared.donor_units, weights):
        print(f"  {donor}: {w:.4f}")


if __name__ == "__main__":
    main()