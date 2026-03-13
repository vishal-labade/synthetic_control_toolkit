# Synthetic Control Toolkit

A lightweight toolkit for estimating causal impact using **Synthetic Control Methods (SCM)**.

Synthetic control is used when randomized A/B tests are impossible (for example geo rollouts, policy changes, or product launches).  
Instead of comparing treated vs untreated units directly, we construct a **synthetic counterfactual** from a weighted combination of control units.


## Architecture:

![alt text](image.png)



## Synthetic Control Engine:

![alt text](image-1.png)



## Synthetic Control Intuition:

![alt text](image-2.png)

---

## Core Idea

We estimate a synthetic counterfactual:

$$ Y_{synthetic} = sum(w_i * Y_i) $$

Subject to:

$$ w_i ≥ 0  $$

$$ sum(w_i) = 1 $$

The weights are chosen to minimize **pre‑treatment error**.

---

## Example Scenario

A feature is rolled out in **California only**.

We construct synthetic California using other states:

Synthetic CA ≈  
0.40 WA + 0.34 OR + 0.12 AZ + 0.11 TX

Before rollout:

Actual CA ≈ Synthetic CA

After rollout:

Actual CA > Synthetic CA

The gap represents the **estimated treatment effect**.

---

## Features

• Synthetic control estimator  
• Config‑driven experiments  
• Simulated panel dataset generator  
• Placebo inference tests  
• Diagnostic metrics  
• Automated plots  
• Decision memo generation

---

## Quickstart

1. Create environment
```
python -m venv venv
source venv/bin/activate
```

2. Install dependencies: `pip install -r requirements.txt`

3. Generate dataset: `python -m src.simulate`

4. Run experiment: `python -m src.run_experiment --config configs/experiments/geo_rollout_001.yaml`

5. Outputs will appear in: `outputs/geo_rollout_001`