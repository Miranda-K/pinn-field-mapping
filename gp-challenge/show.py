"""Pictures of your GP: `python gp-challenge/show.py line` (after step 3) or `compare` (after step 7)."""

import sys

import matplotlib.pyplot as plt
import numpy as np
from check import coil, random_points

from pinnfield import gp
from pinnfield.noise import noisy_readings

POSITION_SIGMA_M = 0.5e-3  # a guess until I pick a realistic value
HEIGHT_M = 0.032


def line():
    """Bz along a line over the coil, guessed from 5 readings."""
    readings_x = np.array([-0.045, -0.025, -0.005, 0.02, 0.045])
    x = np.linspace(-0.07, 0.07, 200)

    def on_line(x):
        return np.column_stack([x, np.zeros_like(x), np.full_like(x, HEIGHT_M)])

    y = noisy_readings(coil, on_line(readings_x), np.random.default_rng(0), 0.0)[:, 2] * 1e6
    length_scale_m, signal_var, noise_var = 0.02, 60.0**2, 0.67**2  # hand-picked; step 6 learns them
    K = signal_var * gp.rbf_kernel(on_line(readings_x), on_line(readings_x), length_scale_m)
    K_cross = signal_var * gp.rbf_kernel(on_line(x), on_line(readings_x), length_scale_m)
    mean = gp.gp_mean(K, K_cross, y, noise_var)
    std = gp.gp_std(K, K_cross, signal_var, noise_var)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.fill_between(100 * x, mean - 2 * std, mean + 2 * std, color="#2a78d6", alpha=0.2, lw=0, label="±2 std")
    ax.plot(100 * x, mean, color="#2a78d6", lw=2, label="GP guess")
    ax.plot(100 * x, coil(on_line(x))[:, 2] * 1e6, "--", color="#52514e", label="True field")
    ax.plot(100 * readings_x, y, "o", color="#0b0b0b", label="Readings")
    ax.set(xlabel="x (cm)", ylabel="Bz (µT)", title="GP guess of Bz from 5 readings")
    return fig, ax


def compare():
    """Error vs. number of readings for both kernels: median and range over 10 seeds."""
    g = np.linspace(-0.05, 0.05, 21)
    x, y = np.meshgrid(g, g)
    grid = np.column_stack([x.ravel(), y.ravel(), np.full(x.size, HEIGHT_M)])
    truth = coil(grid)
    counts = (10, 20, 40, 80)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    print("Fitting 80 models, about a minute or two...")
    print("readings  " + "  ".join(f"{n:>5}" for n in counts))
    for label, kernel_fn, color in (("Plain", gp.plain_kernel, "#eb6834"), ("Curl-free", gp.curl_free_kernel, "#2a78d6")):
        errors = np.empty((len(counts), 10))
        for i, n in enumerate(counts):
            for seed in range(10):
                rng = np.random.default_rng(seed)
                points = random_points(n, rng)
                B = noisy_readings(coil, points, rng, POSITION_SIGMA_M)
                mean, _ = gp.FieldGP(kernel_fn).fit(points, B).predict(grid)
                errors[i, seed] = 100 * np.sqrt(np.mean((mean - truth) ** 2) / np.mean(truth**2))
        median = np.median(errors, axis=1)
        print(f"{label:<10}" + "  ".join(f"{e:4.1f}%" for e in median))
        ax.fill_between(counts, errors.min(axis=1), errors.max(axis=1), color=color, alpha=0.15, lw=0)
        ax.plot(counts, median, "o-", color=color, lw=2, label=label)
    ax.set(xscale="log", yscale="log", xlabel="Number of readings", ylabel="Error (% of RMS field)",
           title="GP error vs. number of readings (line = median, band = min to max)")
    ax.set_xticks(counts, counts)
    ax.minorticks_off()
    ax.set_yticks([2, 5, 10, 20, 50], ["2", "5", "10", "20", "50"])
    return fig, ax


if __name__ == "__main__":
    views = {"line": line, "compare": compare}
    if len(sys.argv) != 2 or sys.argv[1] not in views:
        sys.exit("Usage: python gp-challenge/show.py line   (or: compare)")
    fig, ax = views[sys.argv[1]]()
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    plt.show()
