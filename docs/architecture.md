# Architecture

The synthetic control pipeline follows a modular architecture.

---

## High Level Flow

![alt text](image.png)

panel data
↓
experiment config
↓
validation
↓
matrix construction
↓
synthetic control optimization
↓
counterfactual generation
↓
treatment effect estimation
↓
placebo diagnostics
↓
report generation

---

## Components

### Data Layer

Responsible for loading and validating panel datasets.

1. Modules
```
src/simulate.py  
src/preprocess.py
```

2. Responsibilities

• Load panel dataset  
• Validate unit/time structure  
• Filter treated and donor units

---

### Preprocessing Layer

Transforms panel data into modeling matrices.

Outputs
```
y_pre_treated  
X_pre_donors  
y_post_treated  
X_post_donors
```

---

### Modeling Layer

Synthetic control weight estimation.

Objective

$$ min || Y_treated − X_donors * w ||² $$

Constraints

$$ w_i ≥ 0  $$

$$ sum(w_i) = 1 $$

---

### Inference Layer

Computes treatment effects.

Metrics

• period‑level effect  
• average treatment effect  
• cumulative effect

---

### Diagnostics Layer

Evaluates model quality.

Metrics include

• RMSPE  
• RMSPE ratio  
• donor weight concentration

---

### Reporting Layer

Produces experiment summaries and plots.