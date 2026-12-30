#!/usr/bin/env python3
"""
Asteroid shape generator matching hand-drawn 12-point asteroid silhouettes.

Coordinate system:
    center = (0, 0)
    bounding box roughly [-6, 6] on both axes (total width ~12)
    reference guide circle radius ~5
    12 polygon vertices, straight edges

Shape language:
    - vertices on / outside / deep inside the guide circle
    - deep V notches (a vertex pulled far inward, neighbours pushed out)
    - angle clusters (two vertices close together -> long straight edge)
    - rare extreme “bay” shape: deep concavity on one side, big body on other
    - tiny Perlin jitter for subtle irregularity

Usage:
    python tools/asteroid_gen.py preview --large 30 --medium 30 --small 30
    python tools/asteroid_gen.py export  --large 30 --medium 30 --small 30
"""
from __future__ import annotations

import argparse
from typing import Any

import numpy as np
from perlin_noise import PerlinNoise

TAU = 2.0 * np.pi

# Sketch geometry
REFERENCE_RADIUS = 5.0   # blue guide circle in the drawing
HALF_EXTENT = 6.0        # bounding box: x,y in [-6, 6] => total width 12
DEFAULT_POINTS = 12      # exactly 12 vertices like the sketch

# Per-size personality:
#   large  = chunky, deep notches, many outward/inward swings
#   medium = balanced
#   small  = rounder, smoother, fewer deep notches
SIZE_PARAMS = {
    "large": {
        "out_chance": 0.50, "out_min": 1.05, "out_max": 1.20,
        "in_chance": 0.38, "in_min": 0.62, "in_max": 0.82,
        "normal_min": 0.88, "normal_max": 1.04,
        "deep_notch_chance": 0.65, "deep_min": 0.42, "deep_max": 0.62,
        "cluster_chance": 0.55,
        "extreme_chance": 0.06,
        "perlin_jitter": 0.07,
    },
    "medium": {
        "out_chance": 0.40, "out_min": 1.03, "out_max": 1.16,
        "in_chance": 0.32, "in_min": 0.66, "in_max": 0.84,
        "normal_min": 0.88, "normal_max": 1.04,
        "deep_notch_chance": 0.45, "deep_min": 0.45, "deep_max": 0.68,
        "cluster_chance": 0.40,
        "extreme_chance": 0.03,
        "perlin_jitter": 0.06,
    },
    "small": {
        "out_chance": 0.28, "out_min": 1.02, "out_max": 1.10,
        "in_chance": 0.22, "in_min": 0.72, "in_max": 0.88,
        "normal_min": 0.90, "normal_max": 1.04,
        "deep_notch_chance": 0.20, "deep_min": 0.55, "deep_max": 0.75,
        "cluster_chance": 0.25,
        "extreme_chance": 0.0,
        "perlin_jitter": 0.05,
    },
}


def _make_angles(rng: np.random.Generator, n: int, cluster_chance: float) -> np.ndarray:
    """12 angles around the circle, irregular, with occasional close cluster."""
    gaps = np.full(n, TAU / n, dtype=float)
    gaps *= rng.uniform(0.72, 1.30, n)

    if rng.random() < cluster_chance:
        idx = int(rng.integers(0, n))
        gaps[idx] *= rng.uniform(0.18, 0.35)

    # keep every gap positive and reasonable, then normalise to full circle
    gaps = np.maximum(gaps, TAU / n * 0.18)
    gaps *= TAU / gaps.sum()

    phase = rng.uniform(0.0, TAU)
    angles = np.concatenate(([0.0], np.cumsum(gaps[:-1]))) + phase
    return angles


def _make_radii(
    rng: np.random.Generator,
    angles: np.ndarray,
    params: dict[str, float],
    seed: int,
) -> np.ndarray:
    n = len(angles)
    radii = np.empty(n, dtype=float)

    for i in range(n):
        u = rng.random()
        if u < params["out_chance"]:
            r = rng.uniform(params["out_min"], params["out_max"])
        elif u < params["out_chance"] + params["in_chance"]:
            r = rng.uniform(params["in_min"], params["in_max"])
        else:
            r = rng.uniform(params["normal_min"], params["normal_max"])
        radii[i] = r

    # Deep V notch: one vertex pulled far in, neighbours pushed out
    if rng.random() < params["deep_notch_chance"]:
        idx = int(rng.integers(0, n))
        radii[idx] = rng.uniform(params["deep_min"], params["deep_max"])
        left = (idx - 1) % n
        right = (idx + 1) % n
        radii[left] = max(radii[left], rng.uniform(0.95, 1.12))
        radii[right] = max(radii[right], rng.uniform(0.95, 1.12))

    # Rare extreme shape like bottom-middle sketch:
    # deep bay / cluster on one side, big body on the other
    if rng.random() < params["extreme_chance"]:
        bay_center = rng.uniform(0.0, TAU)
        bay_half = rng.uniform(np.deg2rad(55.0), np.deg2rad(85.0))

        for i, a in enumerate(angles):
            d = abs((a - bay_center + np.pi) % TAU - np.pi)
            if d < bay_half:
                radii[i] = rng.uniform(0.24, 0.46)   # zigzag cluster inside
            else:
                radii[i] = rng.uniform(0.98, 1.18)   # main body / triangle

    # Tiny Perlin micro-jitter (keeps noise in the pipeline, but does not smooth
    # away the hand-drawn polygon character)
    pn = PerlinNoise(octaves=2, seed=seed)
    ox = (seed * 37.13) % 1000.0
    oy = (seed * 91.71) % 1000.0

    for i, a in enumerate(angles):
        nval = pn([
            (np.cos(a) * 1.7 + ox) / 100.0,
            (np.sin(a) * 1.7 + oy) / 100.0,
        ])
        radii[i] *= 1.0 + params["perlin_jitter"] * nval * 2.0

    return radii


def generate_shape(
    seed: int,
    size: str = "medium",
    num_points: int = DEFAULT_POINTS,
) -> np.ndarray:
    """
    Return (N, 2) points in roughly [-6, 6] coordinates.

    Straight edges, 12 vertices, star-shaped around origin (no self-intersection).
    """
    rng = np.random.default_rng(seed)
    params = SIZE_PARAMS[size]

    angles = _make_angles(rng, num_points, params["cluster_chance"])
    radii = _make_radii(rng, angles, params, seed) * REFERENCE_RADIUS

    pts = np.stack([radii * np.cos(angles), radii * np.sin(angles)], axis=1)

    # keep inside the -6..6 box (total width 12)
    max_abs = float(np.max(np.abs(pts)))
    if max_abs > HALF_EXTENT:
        pts *= HALF_EXTENT / max_abs

    return pts


def _render_items(items: list[tuple[int, str, int | None]], output: str, cols: int = 10) -> None:
    """Render a list of (seed, size, index) shapes to a PNG grid."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    colors = {"large": "#c0392b", "medium": "#2c6fb5", "small": "#27ae60"}

    rows = (len(items) + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 2.1, rows * 2.1))
    axes = np.atleast_1d(axes).ravel()

    for ax, (seed, size, idx) in zip(axes, items):
        pts = generate_shape(seed, size=size)
        closed = np.vstack([pts, pts[0:1]])

        ax.fill(closed[:, 0], closed[:, 1], alpha=0.25, color=colors[size])
        ax.plot(closed[:, 0], closed[:, 1], color="#d35400", linewidth=1.5)
        ax.scatter(pts[:, 0], pts[:, 1], s=10, color="#d35400", zorder=5)

        ax.add_patch(Circle((0, 0), REFERENCE_RADIUS, fill=False,
                            color="#2c6fb5", linewidth=1.0, alpha=0.7))

        ax.set_xlim(-HALF_EXTENT - 0.5, HALF_EXTENT + 0.5)
        ax.set_ylim(-HALF_EXTENT - 0.5, HALF_EXTENT + 0.5)
        ax.set_aspect("equal")
        ax.grid(True, color="#d9d9d9", linewidth=0.5)
        ax.set_xticks(np.arange(-6, 7, 2))
        ax.set_yticks(np.arange(-6, 7, 2))
        ax.tick_params(labelsize=5)

        if idx is not None:
            ax.set_title(f"{size[0].upper()}{idx} s{seed}", fontsize=7)
        else:
            ax.set_title(f"{size[0].upper()} s{seed}", fontsize=7)

    for ax in axes[len(items):]:
        ax.axis("off")

    plt.tight_layout()
    plt.savefig(output, dpi=140)
    plt.close(fig)
    print(f"Saved {len(items)} shapes to {output}")


def cmd_preview(args: argparse.Namespace) -> None:
    items = []
    seed = args.start
    for size, count in [("large", args.large), ("medium", args.medium), ("small", args.small)]:
        for i in range(count):
            items.append((seed, size, i))
            seed += 1
    _render_items(items, args.output, cols=args.cols)


def _write_gdscript(
    large_seeds: list[int],
    medium_seeds: list[int],
    small_seeds: list[int],
    output: str,
) -> None:
    lines = [
        "class_name AsteroidShapes",
        "extends RefCounted",
        "",
        "# Auto-generated by tools/asteroid_gen.py. Do not edit by hand.",
        "# Coordinates are in [-6, 6] units (total width ~12).",
        "# In Godot, scale by target_radius / AsteroidShapes.HALF_EXTENT.",
        "",
        f"const HALF_EXTENT := {HALF_EXTENT}",
        f"const REFERENCE_RADIUS := {REFERENCE_RADIUS}",
        "",
    ]

    for size, seeds in [("large", large_seeds), ("medium", medium_seeds), ("small", small_seeds)]:
        lines.append(f"const {size.upper()}_SHAPES := [")
        for i, seed in enumerate(seeds):
            pts = generate_shape(seed, size=size)
            pt_str = ", ".join(f"Vector2({p[0]:.4f}, {p[1]:.4f})" for p in pts)
            lines.append(f"\tPackedVector2Array([{pt_str}]),  # {size[0].upper()}{i} seed {seed}")
        lines.append("]")
        lines.append(f"const COUNT_{size.upper()} := {len(seeds)}")
        lines.append("")

    with open(output, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote shapes to {output}")


def cmd_final(args: argparse.Namespace) -> None:
    items = []
    for size, seeds in [("large", args.large_seeds), ("medium", args.medium_seeds), ("small", args.small_seeds)]:
        for seed in seeds:
            items.append((seed, size, None))

    if not items:
        print("No seeds given. Use --large-seeds / --medium-seeds / --small-seeds")
        return

    _render_items(items, args.png_output, cols=args.cols)
    _write_gdscript(args.large_seeds, args.medium_seeds, args.small_seeds, args.output)


def main() -> None:
    parser = argparse.ArgumentParser(description="Asteroid shape generator")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prev = sub.add_parser("preview", help="Render candidate grid PNG")
    p_prev.add_argument("--large", type=int, default=30)
    p_prev.add_argument("--medium", type=int, default=30)
    p_prev.add_argument("--small", type=int, default=30)
    p_prev.add_argument("--start", type=int, default=0)
    p_prev.add_argument("--cols", type=int, default=10)
    p_prev.add_argument("--output", default="tools/previews/candidates.png")
    p_prev.set_defaults(func=cmd_preview)

    p_final = sub.add_parser("final", help="Render chosen seeds to PNG and export GDScript")
    p_final.add_argument("--large-seeds", type=int, nargs="*", default=[])
    p_final.add_argument("--medium-seeds", type=int, nargs="*", default=[])
    p_final.add_argument("--small-seeds", type=int, nargs="*", default=[])
    p_final.add_argument("--cols", type=int, default=10)
    p_final.add_argument("--png-output", default="tools/previews/final_shapes.png")
    p_final.add_argument("--output", default="scenes/asteroide/asteroid_shapes.gd")
    p_final.set_defaults(func=cmd_final)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()