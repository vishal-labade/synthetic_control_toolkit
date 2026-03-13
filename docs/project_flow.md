# Project Flow

This diagram summarizes the pipeline.

Dataset
↓
Experiment Config
↓
Validation
↓
Matrix Construction
↓
Synthetic Control Optimization
↓
Counterfactual Generation
↓
Treatment Effect Estimation
↓
Placebo Testing
↓
Diagnostics
↓
Plots and Decision Memo

---

## Key Outputs

• Synthetic counterfactual time series  
• Treatment effect estimates  
• Donor weights  
• Placebo inference diagnostics  
• Experiment memo

---

## Interpretation Pattern

Pre‑treatment:

Actual ≈ Synthetic

Post‑treatment:

Actual > Synthetic

Gap = Treatment Effect