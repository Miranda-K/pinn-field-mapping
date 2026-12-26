"""Noise model: turn exact simulated fields into realistic sensor readings.

Two independent error sources, applied in the order they happen on the bench:

1. Position error: the probe is meant to be at x but really sits at x + delta,
   so the field is evaluated at x + delta. To first order this shifts the reading
   by (gradient of B)·delta, so it is large near the coil and tiny far away.
2. Sensor jitter: random scatter the chip adds to every reading, wherever it is.

Not modelled: sensor offset and Earth's field (cancelled by the +I/-I
subtraction) and slow drift.
"""

from collections.abc import Callable

import numpy as np

# Jitter of one MLX90393 reading, per sensor axis (X, Y, Z), in tesla. Measured with
# the sensor still, at gain 1X, OSR 3, filter 5; see
# measurements/2026-12-26_mlx90393_static_1m_0deg.csv. Assumes the sensor's axes line
# up with the simulation's axes.
MLX90393_SIGMA_T = (0.45e-6, 0.45e-6, 0.67e-6)


def noisy_readings(
    field_fn: Callable[[np.ndarray], np.ndarray],
    points_m: np.ndarray,
    rng: np.random.Generator,
    position_sigma_m: float,
    sensor_sigma_t: float | tuple[float, float, float] = MLX90393_SIGMA_T,
) -> np.ndarray:
    """Simulate one noisy sensor reading (tesla) at each intended point.

    Train models on the intended points_m, not the shifted ones: on the real rig
    the true probe position is unknown too.

    Keep points several position_sigma_m away from the wire, where the field blows up.

    Args:
        field_fn: maps (m, 3) points in metres to (m, 3) exact B in tesla.
        points_m: (m, 3) intended probe positions in metres.
        rng: seeded generator, so runs are reproducible.
        position_sigma_m: std dev of the placement error along each axis, in metres.
        sensor_sigma_t: std dev of the sensor jitter in tesla, one value or one per axis.

    Returns:
        (m, 3) array of noisy B in tesla.
    """
    points_m = np.asarray(points_m, dtype=float).reshape(-1, 3)
    actual_points_m = points_m + rng.normal(0.0, position_sigma_m, size=points_m.shape)
    jitter_t = rng.normal(0.0, sensor_sigma_t, size=points_m.shape)
    return field_fn(actual_points_m) + jitter_t
