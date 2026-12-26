#!/usr/bin/env python3
"""sheet.py - contact sheet: one picture with 15 frames of a film.

  python3 tools/sheet.py films/<name>              # -> stills/sheet.png
  python3 tools/sheet.py films/<name> --count 15 --cols 5
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--count", type=int, default=15)
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--thumb-w", type=int, default=384)
    ap.add_argument("--out")
    a = ap.parse_args()

    film = Path(a.film)
    if not film.is_absolute():
        film = (Path.cwd() / film).resolve()
    cfg = json.loads((film / "film.json").read_text(encoding="utf-8"))
    files = sorted((film / "frames").glob("f_*.png"))
    if not files:
        sys.exit("sheet.py: no frames in frames/. Render first.")

    count = min(a.count, len(files))
    idx = sorted({round(i * (len(files) - 1) / max(1, count - 1)) for i in range(count)})
    picks = [files[i] for i in idx]
    fps = cfg.get("fps", 60)

    with Image.open(picks[0]) as im0:
        tw = a.thumb_w
        th = round(tw * im0.height / im0.width)
    cols = min(a.cols, len(picks))
    rows = -(-len(picks) // cols)
    gap, margin, title_h, label_h = 6, 10, 44, 22
    W = margin * 2 + cols * tw + (cols - 1) * gap
    H = margin * 2 + title_h + rows * (th + label_h) + (rows - 1) * gap

    sheet = Image.new("RGB", (W, H), (16, 16, 16))
    d = ImageDraw.Draw(sheet)
    d.text((margin, 12), f"{cfg['name']}  -  {len(files)}/{cfg['frames']} frames, {fps} fps, {len(picks)} shown",
           fill=(235, 235, 235), font=font(20))

    for k, f in enumerate(picks):
        r, c = divmod(k, cols)
        x = margin + c * (tw + gap)
        y = margin + title_h + r * (th + label_h + gap)
        with Image.open(f) as im:
            sheet.paste(im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS), (x, y))
        n = int(f.stem.split("_")[1])
        d.text((x + 2, y + th + 3), f"f{n:04d}   {n / fps:.2f}s", fill=(200, 200, 200), font=font(15))

    out = Path(a.out) if a.out else film / "stills" / "sheet.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"sheet: {out}  ({W}x{H}, frames: {', '.join(str(int(f.stem.split('_')[1])) for f in picks)})")


if __name__ == "__main__":
    main()
