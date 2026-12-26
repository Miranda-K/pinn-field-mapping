"""Noise statistics from a static magnetometer recording (sensor not moving).

Usage: python scripts/analyze_static_noise.py measurements/<file>.csv
Input columns are x_uT, y_uT, z_uT, with an optional t_ms column first.
Lines starting with # are metadata.
"""

import argparse
from pathlib import Path

import numpy as np

AXES = ("X", "Y", "Z")
BLOCK_SIZES = (5, 10, 20, 50, 100)


def load_readings(path: Path) -> tuple[np.ndarray | None, np.ndarray]:
    """Return (times in seconds or None, readings in microtesla, shape (n, 3))."""
    rows = [line for line in path.read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#")]
    columns = rows[0].split(",")
    data = np.loadtxt(rows[1:], delimiter=",")
    b_uT = data[:, [columns.index(name) for name in ("x_uT", "y_uT", "z_uT")]]
    t_s = data[:, columns.index("t_ms")] / 1000 if "t_ms" in columns else None
    return t_s, b_uT


def block_mean_std(b_uT: np.ndarray, size: int) -> np.ndarray:
    """Std dev of the means of consecutive blocks of `size` readings, per axis."""
    n_blocks = len(b_uT) // size
    blocks = b_uT[: n_blocks * size].reshape(n_blocks, size, 3)
    return blocks.mean(axis=1).std(axis=0, ddof=1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    t_s, b_uT = load_readings(parser.parse_args().csv)

    n = len(b_uT)
    mean_uT = b_uT.mean(axis=0)
    sigma_uT = b_uT.std(axis=0, ddof=1)
    # Slope of a straight-line fit times the run length = total drift.
    drift_uT = np.polyfit(np.arange(n), b_uT, 1)[0] * n

    print(f"{n} readings, |mean B| = {np.linalg.norm(mean_uT):.1f} uT")
    if t_s is not None:
        duration_s = t_s[-1] - t_s[0]
        print(f"{duration_s:.0f} s long, {1000 * duration_s / (n - 1):.0f} ms per reading")
    print("\naxis  mean_uT  sigma_uT  drift_uT")
    for axis, m, s, d in zip(AXES, mean_uT, sigma_uT, drift_uT):
        print(f"{axis:>4}  {m:7.2f}  {s:8.3f}  {d:+8.2f}")

    # Independent noise averages down as sigma/sqrt(N). Drift doesn't, so
    # measured values above the ideal show where averaging stops helping.
    print("\nStd dev after averaging N readings, measured (ideal), uT")
    print("   N" + "".join(f"{axis:>16}" for axis in AXES))
    for size in BLOCK_SIZES:
        if n // size < 2:  # a std dev needs at least two blocks
            continue
        measured = block_mean_std(b_uT, size)
        ideal = sigma_uT / np.sqrt(size)
        cells = (f"{f'{a:.3f} ({i:.3f})':>16}" for a, i in zip(measured, ideal))
        print(f"{size:4d}" + "".join(cells))


if __name__ == "__main__":
    main()
