#!/usr/bin/env python3
"""render.py - render a film's frames with Blender.

Skips frames that already exist, so a stopped render continues where it left off.
A frame is written to a .part file first and renamed when it is complete.

  python3 tools/render.py films/<name>                   # all frames
  python3 tools/render.py films/<name> --stills 1,90,179 # stills only -> stills/
  python3 tools/render.py films/<name> --start 50 --end 100
  python3 tools/render.py films/<name> --force           # render again
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_blender(given=None):
    cands = [given, os.environ.get("MOTION_BLENDER"), shutil.which("blender")]
    cands += [
        str(ROOT / "tools" / "blender" / "Blender.app" / "Contents" / "MacOS" / "Blender"),
        str(Path.home() / "Applications" / "Blender.app" / "Contents" / "MacOS" / "Blender"),
        "/Applications/Blender.app/Contents/MacOS/Blender",
    ]
    for c in cands:
        if c and Path(c).exists():
            return str(c)
    sys.exit("render.py: Blender not found. Run install or pass --blender PATH.")


def load_config(film):
    with open(film / "film.json", "r", encoding="utf-8") as f:
        return json.load(f)


def run_one(blender, scene, frame, out):
    cmd = [
        blender, "-b", "--factory-startup", "-noaudio",
        "--python", str(scene), "--",
        "--frame", str(frame), "--out", str(out),
    ]
    r = subprocess.run(cmd, cwd=str(scene.parent), capture_output=True, text=True)
    if r.returncode != 0 or not out.exists() or out.stat().st_size == 0:
        tail = "\n".join((r.stdout + "\n" + r.stderr).strip().splitlines()[-12:])
        raise RuntimeError(f"frame {frame} failed (exit {r.returncode})\n{tail}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film", help="film folder, e.g. films/probe_sphere_light")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=0, help="last frame (default: film.json frames)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stills", help="comma list of frame numbers -> stills/ only")
    ap.add_argument("--blender")
    a = ap.parse_args()

    film = Path(a.film)
    if not film.is_absolute():
        film = (Path.cwd() / film).resolve()
    cfg = load_config(film)
    scene = film / "scene.py"
    if not scene.exists():
        sys.exit(f"render.py: missing {scene}")
    blender = find_blender(a.blender)

    frames_dir = film / "frames"
    frames_dir.mkdir(exist_ok=True)
    stills_dir = film / "stills"
    stills_dir.mkdir(exist_ok=True)

    if a.stills:
        for n in [int(x) for x in a.stills.split(",")]:
            out = stills_dir / f"still_{n:04d}.png"
            out_part = stills_dir / f".part_{n:04d}.png"
            t0 = time.time()
            try:
                run_one(blender, scene, n, out_part)
            except RuntimeError as e:
                out_part.unlink(missing_ok=True)
                sys.exit(str(e))
            os.replace(out_part, out)
            print(f"still {n} -> {out.name}  ({time.time() - t0:.1f}s)")
        return

    total = cfg["frames"]
    end = a.end or total
    todo = [n for n in range(a.start, end + 1)
            if a.force or not (frames_dir / f"f_{n:04d}.png").exists()]
    done = (end - a.start + 1) - len(todo)
    print(f"{cfg['name']}: frames {a.start}-{end}, {done} already done, {len(todo)} to render")
    if not todo:
        return

    t_start = time.time()
    times = []
    try:
        for i, n in enumerate(todo, 1):
            out = frames_dir / f"f_{n:04d}.png"
            part = frames_dir / f".part_{n:04d}.png"
            t0 = time.time()
            try:
                run_one(blender, scene, n, part)
            except RuntimeError as e:
                part.unlink(missing_ok=True)
                print(f"STOP: {e}")
                sys.exit(1)
            os.replace(part, out)
            dt = time.time() - t0
            times.append(dt)
            avg = sum(times) / len(times)
            eta = avg * (len(todo) - i) / 60
            print(f"[{i}/{len(todo)}] frame {n:04d}  {dt:.1f}s  avg {avg:.1f}s  eta {eta:.1f} min", flush=True)
    except KeyboardInterrupt:
        print("\nstopped. Run the same command again to continue.")
        sys.exit(130)

    mins = (time.time() - t_start) / 60
    print(f"done: {len(todo)} frames in {mins:.1f} min ({sum(times) / len(times):.1f}s per frame)")


if __name__ == "__main__":
    main()
