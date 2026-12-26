#!/usr/bin/env python3
"""encode.py - frames + sound -> MP4 (H.264, yuv420p, AAC).

  python3 tools/encode.py films/<name>              # -> out/<name>.mp4
  python3 tools/encode.py films/<name> --crf 18 --no-audio
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_ffmpeg(name, given=None):
    cands = [given, os.environ.get("MOTION_" + name.upper()), shutil.which(name)]
    cands += [
        str(ROOT / "tools" / "bin" / name),
        f"/usr/local/bin/{name}",
        f"/opt/homebrew/bin/{name}",
    ]
    for c in cands:
        if c and Path(c).exists():
            return str(c)
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--sound", help="sound file (default: sound/mix.wav)")
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()

    film = Path(a.film)
    if not film.is_absolute():
        film = (Path.cwd() / film).resolve()
    cfg = json.loads((film / "film.json").read_text(encoding="utf-8"))
    fps, total = cfg["fps"], cfg["frames"]
    ffmpeg = find_ffmpeg("ffmpeg")
    if not ffmpeg:
        sys.exit("encode.py: ffmpeg not found. Run install or put ffmpeg in tools/bin/.")
    ffprobe = find_ffmpeg("ffprobe")

    missing = [n for n in range(1, total + 1) if not (film / "frames" / f"f_{n:04d}.png").exists()]
    if missing:
        sys.exit(f"encode.py: {len(missing)} frame(s) missing, first: f_{missing[0]:04d}. Render first.")

    out = Path(a.out) if a.out else film / "out" / f"{cfg['name']}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)

    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "warning",
           "-framerate", str(fps), "-start_number", "1", "-i", str(film / "frames" / "f_%04d.png")]
    sound = None
    if not a.no_audio:
        sound = Path(a.sound) if a.sound else film / "sound" / "mix.wav"
        if not sound.exists():
            sys.exit(f"encode.py: missing sound {sound}. Run the film's sound.py first, or use --no-audio.")
        cmd += ["-i", str(sound)]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-pix_fmt", "yuv420p",
            "-movflags", "+faststart"]
    if sound:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]
    cmd += ["-frames:v", str(total), str(out)]

    print(" ".join(cmd))
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(f"encode.py: ffmpeg failed (exit {r.returncode})")
    print(f"video: {out}  ({out.stat().st_size / 1e6:.2f} MB)")

    if ffprobe:
        p = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_frames",
                            "-show_entries", "format=duration,size", "-of", "default=nw=1", str(out)],
                           capture_output=True, text=True)
        print(p.stdout.strip())


if __name__ == "__main__":
    main()
