"""Check your answers: `python gp-challenge/check.py 1` for step 1, or no number for all."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pinnfield import gp
from pinnfield.biot_savart import loop_field
from pinnfield.noise import noisy_readings


def need(ok, hint):
    if not ok:
        raise AssertionError(hint)


def shaped(value, shape):
    need(value is not None, "Your function returned None. Did you forget `return`?")
    need(np.shape(value) == shape, f"Expected shape {shape}, got {np.shape(value)}.")
    return np.asarray(value)


def close(value, expected, hint, tol=1e-3):
    need(np.allclose(value, expected, atol=tol, rtol=0), f"{hint}\nExpected:\n{np.round(expected, 4)}\nGot:\n{np.round(value, 4)}")


def coil(points_m):
    """The planned coil: 100 turns, 2 cm radius, 0.3 A."""
    return 100 * loop_field(points_m, 0.02, 0.3)


def random_points(n, rng, z=(0.032, 0.032)):
    return np.column_stack([rng.uniform(-0.05, 0.05, (n, 2)), rng.uniform(*z, n)])


def fitted(kernel_fn, seed=0, z=(0.032, 0.032)):
    rng = np.random.default_rng(seed)
    points = random_points(40, rng, z)
    readings = noisy_readings(coil, points, rng, position_sigma_m=0.0)
    return gp.FieldGP(kernel_fn).fit(points, readings), points


def step1():
    a = np.array([[0.0, 0, 0], [0.03, 0, 0]])
    b = np.array([[0.0, 0, 0], [0, 0.03, 0], [0, 0, 3.0]])
    K = shaped(gp.rbf_kernel(a, b, 0.03), (2, 3))
    close(K[0, 0], 1, "A point compared with itself should score 1.")
    close(K[0, 1], 0.6065, "One length scale apart should score exp(-1/2). Check the 2 and the squares.")
    close(K[1, 1], 0.3679, "Points sqrt(2) length scales apart should score exp(-1). Did you add up x, y AND z?")
    close(K[0, 2], 0, "Points very far apart should score 0.")


def step2():
    one = np.array([[1.0]])
    close(shaped(gp.gp_mean(one, one, np.array([4.0]), 0.0), (1,)), 4, "With no noise, the guess at a reading should be the reading.")
    close(gp.gp_mean(one, one, np.array([4.0]), 1.0), 2, "Noise as big as the signal should halve the guess. Is noise_var on the diagonal?")
    K = np.array([[1.0, 0.5], [0.5, 1.0]])
    before = K.copy()
    close(shaped(gp.gp_mean(K, np.array([[0.8, 0.2], [0.0, 0.0], [0.5, 0.5]]), np.array([1.0, 3.0]), 0.0), (3,)),
          [0.1333, 0, 1.3333], "Two-reading example is off. Check the order: K_cross @ (inverse of noisy K times y).")
    close(gp.gp_mean(K, np.array([[1.0, 0.0]]), np.array([1.0, 3.0]), 1.0), [0.1333],
          "Two noisy readings are off. The noise goes on the diagonal only: use np.eye, not + noise_var.")
    need(np.array_equal(K, before), "You changed K_train itself. Make a new matrix instead of using +=.")


def step3():
    one = np.array([[1.0]])
    close(shaped(gp.gp_std(one, one, 1.0, 0.0), (1,)), 0, "With no noise, there should be no doubt at a reading.")
    close(gp.gp_std(one, one * 0, 4.0, 0.0), 2, "Far from all data, std should be sqrt(prior_var). Did you take the square root?")
    close(gp.gp_std(one, one, 1.0, 1.0), 0.7071, "One noisy reading is off. Use the same noisy K as step 2.")
    K = np.array([[1.0, 0.5], [0.5, 1.0]])
    close(shaped(gp.gp_std(K, np.array([[0.8, 0.2], [0, 0], [0.5, 0.5]]), 1.0, 0.0), (3,)),
          [0.5538, 1, 0.8165], "Two-reading example is off. You need one number per new place (the diagonal).")
    need(np.isfinite(gp.gp_std(one, one, 1.0 - 1e-12, 0.0)).all(), "Got nan: rounding can make the variance slightly negative. Clip it at 0.")


def step4():
    one = np.array([[1.0]])
    f = gp.negative_log_likelihood
    need(np.ndim(f(one, np.array([0.0]), 1.0)) == 0, "Return a single number.")
    close(f(one, np.array([0.0]), 1.0), 1.2655, "With y = 0 only the 'flexibility' and constant terms are left, and they are off.")
    close(f(one, np.array([2.0]), 1.0), 2.2655, "The 'misfit' term is off: 0.5 * y @ (inverse of noisy K times y).")
    close(f(np.array([[1.0, 0.5], [0.5, 1.0]]), np.array([1.0, 3.0]), 1.0), 4.7654, "Two-reading example is off. Check that n is the number of readings.")
    need(np.isfinite(f(1e-3 * np.eye(200), np.ones(200), 1e-6)), "Got inf: the determinant underflowed. Use np.linalg.slogdet.")


def step5():
    rng = np.random.default_rng(0)
    a, b = rng.uniform(-0.05, 0.05, (2, 3)), rng.uniform(-0.05, 0.05, (4, 3))
    K = shaped(gp.plain_kernel(a, b, 0.03), (6, 12))
    r = gp.rbf_kernel(a, b, 0.03)
    close(K[:3, :3], r[0, 0] * np.eye(3), "The first 3x3 block should be (similarity of a[0], b[0]) times the identity.")
    close(K[3:, 6:9], r[1, 2] * np.eye(3), "Blocks are in the wrong order. Try swapping the two arguments.")


def _reconstructs(kernel_fn):
    g = np.linspace(-0.05, 0.05, 21)
    x, y = np.meshgrid(g, g)
    grid = np.column_stack([x.ravel(), y.ravel(), np.full(x.size, 0.032)])
    truth = coil(grid)
    for seed in range(3):
        model, points = fitted(kernel_fn, seed)
        mean, std = model.predict(grid)
        shaped(mean, truth.shape), shaped(std, truth.shape)
        need(np.abs(mean).max() < 1, "Predictions are far too big. Multiply by self.scale_t to get back to tesla.")
        error = np.sqrt(np.mean((mean - truth) ** 2) / np.mean(truth**2))
        need(error < 0.15, f"Error is {error:.0%} of the field, should be under 15%. Is K_cross (new points, training points), in that order?")
        inside = np.mean(np.abs(mean - truth) < 2 * std)
        need(inside > 0.8, f"Only {inside:.0%} of the truth is within 2 std. Did you multiply std by self.scale_t, and square noise_std?")
        far = model.predict(np.array([[1.0, 0, 0.032]]))[1].min()
        need(far > 10 * model.predict(points)[1].mean(), "Std should be much bigger 1 m away than at the readings.")
    print(f"        fitted length scale: {100 * model.length_scale_m:.1f} cm, last error: {error:.1%}")


def step6():
    model, _ = fitted(gp.plain_kernel)
    need(hasattr(model, "length_scale_m") and hasattr(model, "noise_std"), "fit should save self.length_scale_m and self.noise_std.")
    need(0.015 <= model.length_scale_m <= 0.04, f"It picked a length scale of {100 * model.length_scale_m:.1f} cm. Expected 2 to 3 cm. Is the lowest score winning?")
    print(f"        fitted length scale: {100 * model.length_scale_m:.1f} cm")


def step7():
    _reconstructs(gp.plain_kernel)


def _curl_ratio(kernel_fn):
    """Largest curl of the predicted field, relative to its largest derivative."""
    model, _ = fitted(kernel_fn, z=(0.025, 0.040))
    q = random_points(20, np.random.default_rng(1), z=(0.027, 0.038))
    h = 1e-5
    J = np.stack([(model.predict(q + h * e)[0] - model.predict(q - h * e)[0]) / (2 * h) for e in np.eye(3)], axis=-1)
    return np.abs(J - J.transpose(0, 2, 1)).max() / np.abs(J).max()


def step8():
    l, h = 0.03, 1e-4
    rng = np.random.default_rng(0)
    a, b = rng.uniform(-0.05, 0.05, (3, 3)), rng.uniform(-0.05, 0.05, (4, 3))
    K = shaped(gp.curl_free_kernel(a, b, l), (9, 12))

    def k_phi(p, q):
        return l**2 * np.exp(-np.sum((p - q) ** 2) / (2 * l**2))

    e = h * np.eye(3)
    for m in range(3):
        for n in range(4):
            slope = [[(k_phi(a[m] + e[i], b[n] + e[j]) - k_phi(a[m] + e[i], b[n] - e[j])
                       - k_phi(a[m] - e[i], b[n] + e[j]) + k_phi(a[m] - e[i], b[n] - e[j])) / (4 * h**2)
                      for j in range(3)] for i in range(3)]
            block = K[3 * m : 3 * m + 3, 3 * n : 3 * n + 3]
            close(block, slope, f"Block (point {m}, point {n}) doesn't match the slope of the phi kernel. "
                  "Check the formula first, then the transpose before reshape.", tol=1e-4)
    _reconstructs(gp.curl_free_kernel)
    curl, plain = _curl_ratio(gp.curl_free_kernel), _curl_ratio(gp.plain_kernel)
    need(curl < 1e-5, f"Predictions still have curl ({curl:.1e} relative).")
    print(f"        relative curl: plain {plain:.2f}, curl-free {curl:.0e}")


STEPS = {"1": step1, "2": step2, "3": step3, "4": step4, "5": step5, "6": step6, "7": step7, "8": step8}

if __name__ == "__main__":
    for name in sys.argv[1:] or STEPS:
        if name not in STEPS:
            sys.exit("Pick a step from 1 to 8.")
        try:
            STEPS[name]()
        except NotImplementedError:
            sys.exit(f"Step {name}: not written yet. Finish it on the tutorial page, then copy your gp.py again.")
        except AssertionError as problem:
            sys.exit(f"Step {name}: not yet.\n{problem}")
        print(f"Step {name}: passed!")
