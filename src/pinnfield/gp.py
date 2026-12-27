"""Gaussian process (GP) baseline for reconstructing B from a few noisy readings.

Two models share all the code and differ only in the kernel:
    FieldGP(plain_kernel)      each component of B is its own smooth function
    FieldGP(curl_free_kernel)  B = -grad(phi), the same assumption the PINN makes
"""

import numpy as np
from scipy.optimize import minimize


def rbf_kernel(a_m: np.ndarray, b_m: np.ndarray, length_scale_m: float) -> np.ndarray:
    """Similarity of every point in a (m, d) to every point in b (n, d), shape (m, n)."""
    raise NotImplementedError  # Step 1


def gp_mean(
    K_train: np.ndarray, K_cross: np.ndarray, y: np.ndarray, noise_var: float
) -> np.ndarray:
    """Best guess at q new places from n readings y.

    K_train: (n, n) covariance between readings. K_cross: (q, n) new places vs. readings.
    """
    raise NotImplementedError  # Step 2


def gp_std(
    K_train: np.ndarray, K_cross: np.ndarray, prior_var: float, noise_var: float
) -> np.ndarray:
    """Std dev of the true value (sensor noise not included) at the q new places."""
    raise NotImplementedError  # Step 3


def negative_log_likelihood(K_train: np.ndarray, y: np.ndarray, noise_var: float) -> float:
    """How badly these settings explain the readings y (lower is better)."""
    raise NotImplementedError  # Step 4


def plain_kernel(a_m: np.ndarray, b_m: np.ndarray, length_scale_m: float) -> np.ndarray:
    """Kernel for 3-component B with no physics, shape (3m, 3n).

    Order: Bx, By, Bz of point 0, then Bx, By, Bz of point 1, and so on.
    """
    raise NotImplementedError  # Step 5


class FieldGP:
    """GP for the whole field B. Assumes one noise level everywhere, which is only
    roughly true here: position error hurts more where the field is steep."""

    def __init__(self, kernel_fn):
        self.kernel_fn = kernel_fn

    def fit(self, points_m: np.ndarray, B_t: np.ndarray) -> "FieldGP":
        """Learn length scale, signal size and noise from (n, 3) points and (n, 3) B."""
        self.points_m = np.asarray(points_m, dtype=float)
        # B is ~1e-5 T, which the optimizer handles badly, so work in units of the RMS.
        self.scale_t = np.sqrt(np.mean(np.square(B_t)))
        self.y = (B_t / self.scale_t).ravel()  # Bx, By, Bz of point 0, then point 1, ...

        def loss(log_settings: np.ndarray) -> float:
            length_scale_m, signal_std, noise_std = np.exp(log_settings)
            raise NotImplementedError  # Step 6a

        # Logs keep all three settings positive. Several starts, because one can get stuck.
        bounds = np.log([(0.005, 0.3), (0.01, 100.0), (1e-4, 1.0)])
        fits = [
            minimize(loss, np.log([start_m, 1.0, 0.05]), bounds=bounds, method="L-BFGS-B")
            for start_m in (0.015, 0.03, 0.08)
        ]
        best = min(fits, key=lambda result: result.fun)
        self.length_scale_m, self.signal_std, self.noise_std = np.exp(best.x)
        return self

    def predict(self, points_m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Mean and std dev of B at (q, 3) points, each (q, 3) in tesla."""
        raise NotImplementedError  # Step 6b


def curl_free_kernel(a_m: np.ndarray, b_m: np.ndarray, length_scale_m: float) -> np.ndarray:
    """Kernel for B = -grad(phi), same shape and order as plain_kernel."""
    raise NotImplementedError  # Step 7
