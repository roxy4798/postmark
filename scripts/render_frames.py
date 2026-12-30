#!/usr/bin/env python3
"""Deterministic stamp-in motion, frame by frame (Remotion-style, stdlib only).

The web page plays this exact choreography in CSS (`stampin` keyframes):
the cancellation mark falls, overshoots, settles at -4.3 degrees.
This script renders the same timeline as numbered SVG frames so the motion
can be reviewed, diffed, or fed to a video encoder without any dependency.
Frame n is a pure function of n: same input, same bytes, every run.

Usage: python3 scripts/render_frames.py [outdir] [frames] [fps]
"""
import math, os, sys

FPS = 30
DURATION = 0.45  # seconds, matches CSS
# keyframes: (t, rotate_deg, scale, opacity) — identical to server.py CSS
KEYS = [(0.00, -7.0, 1.55, 0.0), (0.55, -4.0, 0.965, 1.0),
        (0.75, -4.6, 1.012, 1.0), (1.00, -4.3, 1.0, 1.0)]


def ease(x):  # cubic-bezier(.2,1.4,.3,1) approximation, deterministic
    return 1 - (1 - x) ** 3 + 0.4 * x * (1 - x) ** 2


def at(t):
    """Interpolated (rotate, scale, opacity) at normalised time t in [0,1]."""
    t = min(max(t, 0.0), 1.0)
    for (t0, r0, s0, o0), (t1, r1, s1, o1) in zip(KEYS, KEYS[1:]):
        if t0 <= t <= t1:
            k = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            return (r0 + (r1 - r0) * k, s0 + (s1 - s0) * k, o0 + (o1 - o0) * k)
    return KEYS[-1][1:]


def frame_svg(n, total):
    rot, scale, op = at(n / max(total - 1, 1))
    waves = "".join(
        f'<path d="M140 {y} q14 -11 28 0 t28 0 t28 0 t28 0" fill="none" '
        f'stroke="#274b7a" stroke-width="2.2" stroke-linecap="round" opacity=".75"/>'
        for y in (48, 75, 102))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 150" '
            f'width="600" height="300"><rect width="300" height="150" fill="#ece3cd"/>'
            f'<g opacity="{op:.3f}" transform="translate(114 75) rotate({rot:.3f}) '
            f'scale({scale:.4f}) translate(-114 -75)">'
            f'<circle cx="78" cy="75" r="56" fill="none" stroke="#274b7a" stroke-width="2.2" opacity=".85"/>'
            f'<circle cx="78" cy="75" r="45" fill="none" stroke="#274b7a" stroke-width="1" opacity=".7"/>'
            f'<text x="78" y="58" text-anchor="middle" font-family="monospace" font-size="12" '
            f'letter-spacing="2" fill="#274b7a">SPRITE POST</text>'
            f'<text x="78" y="80" text-anchor="middle" font-family="monospace" font-size="15" '
            f'font-weight="bold" fill="#274b7a">DUEPOST</text>'
            f'<text x="78" y="100" text-anchor="middle" font-family="monospace" font-size="11" '
            f'letter-spacing="2" fill="#274b7a">KEY OUTSIDE</text>{waves}</g></svg>\n')


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "frames"
    total = int(sys.argv[2]) if len(sys.argv) > 2 else round(DURATION * FPS)
    os.makedirs(outdir, exist_ok=True)
    for n in range(total):
        with open(os.path.join(outdir, f"frame-{n:03d}.svg"), "w") as f:
            f.write(frame_svg(n, total))
    print(f"{total} frames at {FPS}fps -> {outdir}/ (deterministic, stdlib only)")


if __name__ == "__main__":
    main()
