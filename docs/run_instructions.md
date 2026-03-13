# Detailed Run Instructions

This document provides step‑by‑step instructions for running the synthetic control pipeline.

---

## 1. Clone Repository

git clone <repo_url>
cd synthetic_control_toolkit

---

## 2. Create Python Environment

python -m venv venv
source venv/bin/activate

---

## 3. Install Dependencies

pip install -r requirements.txt

---

## 4. Generate Example Dataset

The simulator creates a realistic panel dataset.

python -m src.simulate

Output:

data/raw/simulated_geo_panel.csv

Dataset characteristics:

• 10 regions  
• weekly observations  
• one treated unit (CA)  
• simulated intervention

---

## 5. Configure Experiment

Experiments are defined in YAML files.

configs/experiments/geo_rollout_001.yaml

Example parameters:

treated_unit: CA
donor_units: [WA, OR, AZ, TX, UT, NM]
intervention_date: 2025‑04‑06

---

## 6. Run Experiment

python -m src.run_experiment --config configs/experiments/geo_rollout_001.yaml

Pipeline stages:

1. Load panel dataset
2. Validate experiment configuration
3. Construct treated and donor matrices
4. Fit synthetic control weights
5. Estimate treatment effect
6. Run placebo tests
7. Generate plots
8. Write experiment memo

---

## 7. Inspect Outputs

Outputs directory:

outputs/geo_rollout_001

Contains:

weights.csv
series_comparison.csv
diagnostics.json
treated_vs_synthetic.png
treatment_effect.png
donor_weights.png
placebo_distribution.png
decision_memo.md