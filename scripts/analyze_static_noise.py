"""Noise statistics from a static magnetometer recording (sensor not moving).

Usage: python scripts/analyze_static_noise.py measurements/<file>.csv
Input columns are x_uT, y_uT, z_uT; lines starting with # are metadata.
"""

import argparse
from pathlib import Path

import numpy as np

AXES = ("X", "Y", "Z")
BLOCK_SIZES = (5, 10, 20, 50, 100)


def load_readings(path: Path) -> np.ndarray:
    """Return readings in microtesla, shape (n_readings, 3)."""
    rows = [line for line in path.read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#")]
    return np.loadtxt(rows[1:], delimiter=",")  # rows[0] is the column names


def block_mean_std(b_uT: np.ndarray, size: int) -> np.ndarray:
    """Std dev of the means of consecutive blocks of `size` readings, per axis."""
    n_blocks = len(b_uT) // size
    blocks = b_uT[: n_blocks * size].reshape(n_blocks, size, 3)
    return blocks.mean(axis=1).std(axis=0, ddof=1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    b_uT = load_readings(parser.parse_args().csv)

    n = len(b_uT)
    mean_uT = b_uT.mean(axis=0)
    sigma_uT = b_uT.std(axis=0, ddof=1)
    # Slope of a straight-line fit times the run length = total drift.
    drift_uT = np.polyfit(np.arange(n), b_uT, 1)[0] * n

    print(f"{n} readings, |mean B| = {np.linalg.norm(mean_uT):.1f} uT\n")
    print("axis  mean_uT  sigma_uT  drift_uT")
    for axis, m, s, d in zip(AXES, mean_uT, sigma_uT, drift_uT):
        print(f"{axis:>4}  {m:7.2f}  {s:8.3f}  {d:+8.2f}")

    # Independent noise averages down as sigma/sqrt(N). Drift doesn't, so
    # measured values above the ideal show where averaging stops helping.
    print("\nStd dev after averaging N readings, measured (ideal), uT")
    print("   N" + "".join(f"{axis:>16}" for axis in AXES))
    for size in BLOCK_SIZES:
        measured = block_mean_std(b_uT, size)
        ideal = sigma_uT / np.sqrt(size)
        cells = (f"{f'{a:.3f} ({i:.3f})':>16}" for a, i in zip(measured, ideal))
        print(f"{size:4d}" + "".join(cells))


if __name__ == "__main__":
    main()
