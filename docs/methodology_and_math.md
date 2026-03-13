# Methodology and Mathematical Background

Synthetic control constructs a counterfactual outcome using weighted donor units.

---

## Mathematical Formulation

Let

Y_treated be the treated unit
X_donors be the donor matrix

We solve

$$ min_w || Y_treated − X_donors * w ||² $$

Subject to

$$ w_i ≥ 0 $$

$$ sum(w_i) = 1 $$

---

## Counterfactual Estimation

The synthetic outcome is:

$$ Y_{synthetic} = X_{donors} * w $$

Treatment effect

$$ \tau_t = Y_{actual} − Y_{synthetic} $$

---

## Assumptions

Synthetic control assumes

1. The treated unit lies within the convex hull of donors.
2. Pre‑treatment trends capture latent confounders.
3. Donor units are unaffected by the treatment.

---

## Why SCM Works

The method implicitly controls for unobserved confounders when they affect treated and donor units similarly before treatment.