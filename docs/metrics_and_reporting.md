# Metrics and Reporting

The toolkit produces multiple diagnostics to evaluate causal impact.

---

## Pre‑Fit Diagnostics

### RMSPE

Root Mean Squared Prediction Error

$$ RMSPE = sqrt(mean((Y − Y_{hat)}^2)) $$

Measures how well the synthetic control reproduces the treated unit before treatment.

Lower RMSPE indicates stronger fit.

---

## RMSPE Ratio

$$ RMSPE_{ratio} = RMSPE_{post} / RMSPE_{pre} $$

Large ratios indicate divergence after treatment.

---

## Treatment Effect

Treatment effect at time t:

$$ \tau_t = Y_t − Y_{hat_t} $$

---

## Average Treatment Effect

$$ ATE = mean(\tau_t) $$

---

## Cumulative Treatment Effect

$$ Cumulative\_effect = sum(\tau_t) $$

---

## Percent Lift

$$ Percent\_lift = sum(Y − Y_{hat}) / sum(Y_{hat}) $$

---

## Donor Diagnostics

Maximum weight indicates donor dominance.

Effective donors can be measured as

$$ N_{eff} = 1 / sum(w_{i}^2) $$

Higher N_eff indicates diversified synthetic control.

---

## Placebo Tests

Each donor is treated as if it were treated.

The distribution of placebo effects is compared to the real treatment effect.

If the treated effect lies in the extreme tail, causal evidence is stronger.