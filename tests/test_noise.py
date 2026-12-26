"""Check that the noise model adds the right amount of error, in the right place."""

import numpy as np

from pinnfield.biot_savart import loop_field, loop_field_on_axis
from pinnfield.noise import MLX90393_SIGMA_T, noisy_readings

RADIUS_M = 0.05
CURRENT_A = 1.0
N = 20_000
# A std dev estimated from N samples is itself off by ~1/sqrt(2N) = 0.5%, so 3% is safe.
RTOL = 0.03


def coil(points_m: np.ndarray) -> np.ndarray:
    return loop_field(points_m, RADIUS_M, CURRENT_A, n_segments=200)


def uniform_field(points_m: np.ndarray) -> np.ndarray:
    return np.tile([1e-6, 2e-6, 3e-6], (len(points_m), 1))


def test_zero_noise_returns_exact_field():
    points = np.array([[0.0, 0.0, 0.03], [0.01, 0.02, 0.05]])
    readings = noisy_readings(coil, points, np.random.default_rng(0), 0.0, 0.0)
    np.testing.assert_array_equal(readings, coil(points))


def test_sensor_jitter_has_the_right_size_on_each_axis():
    readings = noisy_readings(uniform_field, np.zeros((N, 3)), np.random.default_rng(0), 0.0)
    error = readings - uniform_field(readings)
    np.testing.assert_allclose(error.std(axis=0), MLX90393_SIGMA_T, rtol=RTOL)
    # Unbiased: the mean error is within 5 standard errors of zero.
    assert np.all(np.abs(error.mean(axis=0)) < 5 * np.array(MLX90393_SIGMA_T) / np.sqrt(N))


def test_position_error_does_nothing_in_a_uniform_field():
    points = np.zeros((100, 3))
    readings = noisy_readings(uniform_field, points, np.random.default_rng(0), 1e-3, 0.0)
    np.testing.assert_array_equal(readings, uniform_field(points))


def test_position_error_matches_analytic_gradient_on_axis():
    # For small shifts, error = gradient × shift. On axis, differentiating the exact
    # formula gives dBz/dz = -3z·Bz / (R² + z²). Then div B = 0 and symmetry give
    # dBx/dx = dBy/dy = -(dBz/dz) / 2.
    z, position_sigma_m = 0.04, 1e-4
    dBz_dz = -3 * z * loop_field_on_axis(z, RADIUS_M, CURRENT_A) / (RADIUS_M**2 + z**2)
    expected = np.abs(dBz_dz) * position_sigma_m * np.array([0.5, 0.5, 1.0])

    points = np.tile([0.0, 0.0, z], (N, 1))
    readings = noisy_readings(coil, points, np.random.default_rng(0), position_sigma_m, 0.0)
    np.testing.assert_allclose(readings.std(axis=0), expected, rtol=RTOL)


def test_same_seed_same_readings():
    points = np.array([[0.0, 0.0, 0.03]])
    a, b, c = (noisy_readings(coil, points, np.random.default_rng(s), 1e-3) for s in (1, 1, 2))
    np.testing.assert_array_equal(a, b)
    assert not np.array_equal(a, c)
