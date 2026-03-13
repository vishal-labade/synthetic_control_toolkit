from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from scipy.optimize import minimize


@dataclass
class FitResult:
    weights: np.ndarray
    success: bool
    status: int
    message: str
    objective_value: float


def _project_to_simplex(v: np.ndarray) -> np.ndarray:
    """
    Project a vector onto the probability simplex:
        w_i >= 0, sum(w_i) = 1
    """
    v = np.asarray(v, dtype=float)
    if v.ndim != 1:
        raise ValueError("Input must be 1D.")

    n = v.shape[0]
    u = np.sort(v)[::-1]
    cssv = np.cumsum(u)
    rho = np.nonzero(u * np.arange(1, n + 1) > (cssv - 1))[0]
    if len(rho) == 0:
        return np.full(n, 1.0 / n)

    rho = rho[-1]
    theta = (cssv[rho] - 1) / (rho + 1.0)
    w = np.maximum(v - theta, 0.0)
    return w


def fit_synthetic_control(
    y_pre_treated: np.ndarray,
    x_pre_donors: np.ndarray,
) -> FitResult:
    """
    Fit classic synthetic control weights.

    Minimizes:
        || y_pre_treated - X_pre_donors @ w ||^2

    Subject to:
        w_i >= 0
        sum(w_i) = 1
    """
    y = np.asarray(y_pre_treated, dtype=float).reshape(-1)
    x = np.asarray(x_pre_donors, dtype=float)

    if x.ndim != 2:
        raise ValueError("x_pre_donors must be 2D.")
    if y.shape[0] != x.shape[0]:
        raise ValueError("Treated vector and donor matrix must have same number of rows.")

    n_donors = x.shape[1]
    if n_donors == 0:
        raise ValueError("At least one donor unit is required.")

    # Scale the optimization problem for numerical stability.
    y_mean = float(np.mean(y))
    y_std = float(np.std(y))
    scale = y_std if y_std > 1e-8 else max(abs(y_mean), 1.0)

    y_scaled = y / scale
    x_scaled = x / scale

    def objective(w: np.ndarray) -> float:
        residual = y_scaled - x_scaled @ w
        return float(np.sum(residual ** 2))

    # Better starting point:
    # ordinary least squares -> project to simplex.
    try:
        w_ls, *_ = np.linalg.lstsq(x_scaled, y_scaled, rcond=None)
        init_w = _project_to_simplex(w_ls)
    except np.linalg.LinAlgError:
        init_w = np.full(n_donors, 1.0 / n_donors, dtype=float)

    bounds = [(0.0, 1.0) for _ in range(n_donors)]
    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]

    result = minimize(
        objective,
        x0=init_w,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={
            "maxiter": 5000,
            "ftol": 1e-8,
            "disp": False,
        },
    )

    # Fallback: try equal-weight init if projected OLS start gets stuck
    if not result.success:
        fallback_init = np.full(n_donors, 1.0 / n_donors, dtype=float)
        result = minimize(
            objective,
            x0=fallback_init,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={
                "maxiter": 5000,
                "ftol": 1e-8,
                "disp": False,
            },
        )

    return FitResult(
        weights=result.x,
        success=bool(result.success),
        status=int(result.status),
        message=str(result.message),
        objective_value=float(result.fun),
    )


def build_synthetic_series(
    x_all_donors: np.ndarray,
    weights: np.ndarray,
) -> np.ndarray:
    x = np.asarray(x_all_donors, dtype=float)
    w = np.asarray(weights, dtype=float).reshape(-1)

    if x.ndim != 2:
        raise ValueError("x_all_donors must be 2D.")
    if x.shape[1] != w.shape[0]:
        raise ValueError("Number of donor columns must equal number of weights.")

    return x @ w