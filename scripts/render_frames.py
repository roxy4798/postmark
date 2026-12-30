#!/usr/bin/env python3
"""Lusi motion, frame by frame (Remotion-style, stdlib only).

The load moment the page plays: cloth bands weave in left to right,
then the gold verification thread is pulled across and each band knots
shut in order. Frame n is a pure function of n: same input, same
bytes, every run. Feed the frames to any video encoder.

Usage: python3 scripts/render_frames.py [outdir] [frames] [fps]
"""
import hashlib, os, sys

FPS = 30
DURATION = 1.6

def ease(x):
    return 1 - (1 - x) ** 3

def clamp(x): return max(0.0, min(1.0, x))

ROWS = [("Sam", "I will finish the roof repair by 2026-12-27.", "3 DAYS LATE"),
        ("Maya", "I will send you the signed contract by 2026-12-28.", "2 DAYS LATE"),
        ("Jonas", "I promise to deliver the prototype tomorrow.", "DUE TODAY"),
        ("Priya", "We will ship the winter catalogue in 5 days.", "IN 5 DAYS")]
SHADES = ["#26336f", "#42539f", "#8d99c9", "#ccd3ec"]

def band(text, x, y, w, reveal, verified):
    h = hashlib.sha256(text.encode()).digest()
    cols, rows_n = 44, 3
    cw, rh = w / cols, 26 / rows_n
    cells = ""
    shown = int(cols * reveal)
    for r in range(rows_n):
        for c in range(shown):
            bit = h[(r * cols + c) % len(h)] >> ((r + c) % 8) & 1
            diamond = abs(c - cols // 2) + abs(r - 1) * 6
            if bit or diamond < 6:
                cells += (f'<rect x="{x + c*cw:.1f}" y="{y + r*rh:.1f}" width="{cw-1.2:.1f}" '
                          f'height="{rh-1.4:.1f}" fill="{SHADES[(h[(c+r*7) % len(h)]) % 4]}"/>')
    knot = ""
    if verified > 0:
        kx = x + (h[0] / 255) * (w - 60) + 20
        knot = f'<rect x="{kx:.0f}" y="{y+8}" width="24" height="10" fill="#8a6408" opacity="{verified:.3f}"/>'
    return cells + knot

def frame_svg(n, total):
    t = n / max(total - 1, 1) * DURATION
    head = ease(clamp(t / 0.45))
    rows = ""
    for i, (who, text, state) in enumerate(ROWS):
        reveal = ease(clamp((t - 0.1 - i * 0.09) / 0.5))
        verified = ease(clamp((t - 0.85 - i * 0.13) / 0.25))
        y = 196 + i * 92
        rows += (f'<g opacity="{max(reveal, 0.001):.3f}">'
                 f'<text x="48" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="17" '
                 f'font-weight="bold" fill="#171c33">{who}</text>'
                 f'<text x="170" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="19" '
                 f'font-weight="bold" fill="#171c33">“{text}”</text>'
                 f'<text x="752" y="{y}" text-anchor="end" font-family="Helvetica,Arial,sans-serif" '
                 f'font-size="13" font-weight="bold" fill="#171c33">{state}</text>'
                 + band(text, 48, y + 14, 704, reveal, verified) + "</g>")
    pull = ease(clamp((t - 0.8) / 0.65))
    gold_x = 48 + pull * 704
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 560" width="800" height="560">\n'
            f'<rect width="800" height="560" fill="#fcfcfa"/>\n'
            f'<g opacity="{head:.3f}">'
            f'<rect x="48" y="36" width="34" height="34" fill="#26336f"/>'
            f'<path d="M56 36v34M65 36v34M74 36v34" stroke="#8d99c9" stroke-width="2.4"/>'
            f'<path d="M48 48h34M48 57h34M48 66h34" stroke="#fcfcfa" stroke-width="2.4"/>'
            f'<rect x="60" y="55" width="12" height="4" fill="#8a6408"/>'
            f'<text x="96" y="64" font-family="Helvetica,Arial,sans-serif" font-size="34" '
            f'font-weight="bold" fill="#171c33">lusi</text>'
            f'<text x="48" y="122" font-family="Helvetica,Arial,sans-serif" font-size="40" '
            f'font-weight="bold" fill="#171c33">Sam is 3 days late.</text>'
            f'<text x="48" y="150" font-family="Helvetica,Arial,sans-serif" font-size="15" '
            f'fill="#4a5170">Pull the gold thread to verify. Gold means verified exact words.</text></g>\n'
            f'<rect x="48" y="164" width="704" height="3" fill="#d9dcea"/>'
            f'<rect x="48" y="164" width="{pull*704:.1f}" height="3" fill="#8a6408"/>'
            f'<circle cx="{gold_x:.1f}" cy="165" r="7" fill="#8a6408" opacity="{1 if pull>0 else 0}"/>\n'
            f'{rows}\n</svg>\n')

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
