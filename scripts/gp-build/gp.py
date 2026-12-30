"""Gaussian process (GP) baseline for reconstructing B from a few noisy readings.

FieldGP(plain_kernel)      each component of B is its own smooth function
FieldGP(curl_free_kernel)  B = -grad(phi), the same assumption the PINN makes
"""

import numpy as np

# The settings that fit() tries. It keeps the pair that explains the readings best.
LENGTH_SCALES_M = (0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.05, 0.06)
NOISE_STDS = (0.01, 0.02, 0.03, 0.05, 0.1)  # as a fraction of the RMS field


def rbf_kernel(a_m: np.ndarray, b_m: np.ndarray, length_scale_m: float) -> np.ndarray:
    """Similarity of every point in a (m, 3) to every point in b (n, 3), shape (m, n)."""
    #d = a_m[:, None, :] - b_m[None, :, :]
    #distance_sq = np.sum(d**2, axis=2)
    score = np.exp(-0.5 * np.sum((a_m[:, None, :] - b_m[None, :, :]) ** 2, axis=2) / length_scale_m**2)
    return score


def gp_mean(K_train: np.ndarray, K_cross: np.ndarray, y: np.ndarray, noise_var: float) -> np.ndarray:
    """Best guess at q new places from n readings y. K_train is (n, n), K_cross is (q, n)."""
    raise NotImplementedError  # Step 2


def gp_std(K_train: np.ndarray, K_cross: np.ndarray, prior_var: float, noise_var: float) -> np.ndarray:
    """Std dev of the true value (sensor noise not included) at the q new places."""
    raise NotImplementedError  # Step 3


def negative_log_likelihood(K_train: np.ndarray, y: np.ndarray, noise_var: float) -> float:
    """How badly these settings explain the readings y (lower is better)."""
    raise NotImplementedError  # Step 4


def plain_kernel(a_m: np.ndarray, b_m: np.ndarray, length_scale_m: float) -> np.ndarray:
    """Kernel for 3-component B with no physics, shape (3m, 3n), ordered Bx0, By0, Bz0, Bx1, ..."""
    raise NotImplementedError  # Step 5


class FieldGP:
    """GP for the whole field B. Assumes one noise level everywhere, which is only
    roughly true here: position error hurts more where the field is steep."""

    def __init__(self, kernel_fn):
        self.kernel_fn = kernel_fn

    def fit(self, points_m: np.ndarray, B_t: np.ndarray) -> "FieldGP":
        """Learn the length scale and noise from (n, 3) points and (n, 3) readings."""
        self.points_m = points_m
        raise NotImplementedError  # Step 6

    def predict(self, points_m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Mean and std dev of B at (q, 3) points, each (q, 3) in tesla."""
        noise_var = self.noise_std**2
        raise NotImplementedError  # Step 7


def curl_free_kernel(a_m: np.ndarray, b_m: np.ndarray, length_scale_m: float) -> np.ndarray:
    """Kernel for B = -grad(phi), same shape and order as plain_kernel."""
    raise NotImplementedError  # Step 8
