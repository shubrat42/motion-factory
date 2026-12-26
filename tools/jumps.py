#!/usr/bin/env python3
"""jumps.py - compare neighboring frames and print every jump.

A jump is a pair of frames that differs much more than the rest of the film,
or more than the hard limits below.

  python3 tools/jumps.py films/<name>
  python3 tools/jumps.py films/<name> --min-mean 3 --min-changed 40
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

from PIL import Image, ImageChops

SIZE = (480, 270)
LEVEL = 24          # a pixel "changed" if its gray difference is above this (0-255)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--min-mean", type=float, default=3.0, help="flag if mean diff above this")
    ap.add_argument("--min-changed", type=float, default=40.0, help="flag if changed %% above this")
    ap.add_argument("--vs-median", type=float, default=6.0, help="flag if mean is this many times the median")
    ap.add_argument("--verbose", action="store_true", help="print every pair")
    a = ap.parse_args()

    film = Path(a.film)
    if not film.is_absolute():
        film = (Path.cwd() / film).resolve()
    cfg = json.loads((film / "film.json").read_text(encoding="utf-8"))
    fps = cfg.get("fps", 60)
    files = sorted((film / "frames").glob("f_*.png"))
    if len(files) < 2:
        sys.exit("jumps.py: need at least 2 frames in frames/.")

    rows = []
    prev = None
    for f in files:
        n = int(f.stem.split("_")[1])
        cur = Image.open(f).convert("L").resize(SIZE, Image.BILINEAR)
        if prev is not None:
            diff = ImageChops.difference(prev, cur)
            hist = diff.histogram()
            tot = sum(hist)
            mean = sum(i * c for i, c in enumerate(hist)) / tot
            changed = 100.0 * sum(hist[LEVEL + 1:]) / tot
            rows.append((prev_n, n, mean, changed))
        prev, prev_n = cur, n

    med = statistics.median(r[2] for r in rows)
    thr_mean = max(a.min_mean, a.vs_median * med)
    flagged = []
    print(f"{cfg['name']}: {len(files)} frames, {fps} fps, median mean-diff {med:.3f}, "
          f"flag if mean>{thr_mean:.2f} or changed>{a.min_changed:.0f}%")
    print(f"{'pair':>13}  {'mean':>7}  {'changed%':>8}  t")
    for p, n, mean, changed in rows:
        bad = mean > thr_mean or changed > a.min_changed
        if bad:
            flagged.append((p, n, mean, changed))
        mark = "  JUMP" if bad else ""
        if bad or a.verbose:
            print(f"{p:05d} -> {n:05d}  {mean:7.3f}  {changed:8.2f}  {p / fps:5.2f}s{mark}")
    if not flagged:
        print(f"no jumps (max mean {max(r[2] for r in rows):.3f}, max changed {max(r[3] for r in rows):.1f}%)")
    else:
        print(f"{len(flagged)} jump(s): " + ", ".join(f"{p}->{n}" for p, n, _, _ in flagged))


if __name__ == "__main__":
    main()
