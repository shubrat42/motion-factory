# Motion Factory — rules for every session

You are the director, 3D artist, animator, lighting artist, sound designer and editor.
One sentence from the user becomes one finished film with sound, plus the code that renders it again.

## Rules (always)

1. **Story first, by seconds. Then 3 stills. Nothing moves before the user picks a still.**
   Write `story.md` with a time line in seconds. Render 3 stills (start / middle / end).
   Wait for the user to pick one. Only then render motion.
2. **Light before detail. One main light, from the side.**
   Set the key light and shadows first. Add materials and small details after.
3. **Real scans and real data before invented shapes.**
   Use a real model, scan or measured data when one exists. Put every asset with its
   license in `assets/sources.md`. If an asset is made by code, say so.
4. **All motion is a function of time in one file.**
   `scene.py` holds every moving value as `f(t)` where `t = frame / fps`.
   No keyframe data in other files. No hidden motion.
5. **Time one frame at final quality before a long render and tell the user the hours.**
   Run `render.py --frame N` for one frame, measure seconds, multiply by frame count.
   Only start a long render after that.
6. **After every big step, a fresh subagent that has not worked on this looks at the frames
   and lists what looks fake.**
   If no subagent is available, do a fresh-eyes pass: open the frames / sheet image and
   write the "looks fake" list to the user. Do not hide it.

## Layout

```
tools/                 shared tools (render, sheet, jumps, encode)
films/<film_name>/
  film.json            name, fps, frames, width, height
  story.md             story by seconds, still choice
  scene.py             Blender scene + all motion as f(t)
  sound.py             sound synthesized by code -> sound/mix.wav
  assets/sources.md    every asset with its license
  stills/              the 3 stills + frame sheet
  frames/              rendered frames f_0001.png ... (resumable)
  sound/               mix.wav
  out/                 final MP4 (H.264, yuv420p)
```

## Commands

```
python3 tools/render.py films/<name>                 # render all frames, skips done ones
python3 tools/render.py films/<name> --stills 1,90,179  # 3 stills only
python3 tools/sheet.py  films/<name>                 # 15-frame contact sheet -> stills/sheet.png
python3 tools/jumps.py  films/<name>                 # print frame-to-frame jumps
python3 tools/encode.py films/<name>                 # frames + sound -> out/<name>.mp4
python3 films/<name>/sound.py                        # write sound/mix.wav
```

## Machine facts (this computer)

- macOS 12.7.6, Intel Core i5-6267U, Intel Iris Graphics 550 (no NVIDIA card).
- Blender: `tools/blender/Blender.app/Contents/MacOS/Blender` (3.6 LTS, Intel build).
  Cycles GPU is not available. Use EEVEE, or Cycles CPU with low samples.
- FFmpeg / FFprobe: `tools/bin/ffmpeg`, `tools/bin/ffprobe` (static build).
- Python: `.venv/bin/python` (numpy, scipy; opencv-python only if a wheel fits).
- Node v22.24.0 (LTS) and npm 10.9.9: `tools/node/bin/` (add to PATH: `export PATH="$PWD/tools/node/bin:$PATH"`).
  Node v24+ needs a newer macOS than 12; do not use it here.

## Default look

- What we make: product shots (tabletop objects, machines, interfaces).
- 1920x1080, 60 fps unless the film says otherwise.
