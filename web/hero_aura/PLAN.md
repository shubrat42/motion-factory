# Plan: landing page hero animation — "AURA" table light

Status: DRAFT. Waiting for the user's OK. No code written yet.

## 1. Goal

Make one landing page hero section (the first screen a visitor sees). It has a
3D product, animated text, and a call-to-action button. The page is a plain
static site: HTML + CSS + JS. GSAP drives the motion. Three.js draws the 3D.

Default brand (change it if you want): **AURA** — a sculptural table light.
One line: "Light, shaped." Dark page, warm warm key light, ceramic sphere
light on a wood surface (same look as the probe film). The hero shows the 3D
object on the right, the headline on the left.

## 2. What the visitor sees (time line, seconds)

| Time | What happens |
|------|--------------|
| 0.0 | Page loads on a dark background. Object is not there yet. |
| 0.1–0.9 | Headline rises in, line by line, from a mask. |
| 0.5–1.1 | Sub-line and CTA button fade up with a small offset. |
| 0.4–1.6 | 3D object fades in and scales from 0.94 to 1.02 and settles at 1.0. |
| 0.0–2.4 | The warm key light sweeps left to right across the table. |
| 2.4+ | Ambient loop: the light glow breathes slowly, the object turns a few degrees. |
| mouse | Object and text tilt a little with the pointer (parallax, max 4 degrees). |
| scroll | Hero fades and the object drifts back 60 px. |
| click CTA | Button press feedback; no page change (link is `#`). |

Personality: **premium, calm**. Ease out for entrances, ease in for exits.
All motion respects `prefers-reduced-motion`: show the final state, no loop.

## 3. Files

```
web/hero_aura/
  PLAN.md              this plan
  PROMPT.md            the build prompt (paste it to start)
  index.html           page markup, one hero section
  style.css            layout, type, colors (CSS variables at top)
  main.js              ALL motion as functions of time (GSAP timeline + render loop)
  scene.js             Three.js scene: object, light, camera, post effects
  copy.md              every text on the page, one place to edit
  vendor/              gsap.min.js, ScrollTrigger.min.js, three.module.js (from npm, pinned)
  stills/              check screenshots (start / middle / end, desktop + mobile)
  README.md            how to run: python3 -m http.server -> open localhost
```

No build step, no CDN at runtime. Libraries are copied from npm into `vendor/`.

## 4. Stack and machine limits

- Node: `tools/node/bin/node` (v22.24.0) and npm. Used only to install GSAP and Three.js.
- GSAP (free version only; no club plugins like SplitText or ScrollSmoother).
- Three.js: WebGL2. This Mac has Intel Iris 550 — keep the scene light:
  one sphere (about 128 segments), one plane, one area-like light made from
  a spot light + rim light, no heavy shadows, no real-time reflections.
  Target: 60 fps at 1440x900, at least 30 fps on the built-in screen.
- No physics library. No React, no bundler.
- Verification: headless Chrome screenshots + a small FPS counter shown only
  with `?debug=1`.

## 5. Build steps (after the user says go)

1. **Load skills**: `motion-design`, `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`,
   `threejs-lighting-and-gi`, `threejs-bloom`, `threejs-camera-direction`,
   `threejs-exposure-color-grading`, `threejs-visual-validation`.
2. **Setup**: `npm init -y` in `web/hero_aura`, install pinned `gsap` and `three`,
   copy the files into `vendor/`. Write `copy.md` (all text).
3. **Static layout first**: `index.html` + `style.css`, final state, no motion.
   Check one desktop screenshot (1440x900) and one mobile (390x844).
4. **3D scene**: object, table, key light, tone mapping. One still of the scene.
5. **Three still checks**: page with the timeline paused at t=0.0, t=1.2, t=2.4
   (use `?t=` query to freeze time). Look at them, write the "looks fake" list.
   Wait for the user to pick one still before wiring the live motion, as
   CLAUDE.md rule 1 says.
6. **Motion**: GSAP intro timeline, ambient loop, mouse parallax, scroll fade.
   One file `main.js`.
7. **Polish pass**: after the "looks fake" list — fix what is weak, then check again.
8. **Checks**: 3 screenshots at t=0 / 1.2 / 2.4 desktop and mobile; console must be
   clean; FPS with `?debug=1`; reduced-motion on; no horizontal scrollbar at 390 px.
9. **Optional**: record a 6 s loop of the hero to `stills/preview.mp4` (ffmpeg from frames).

## 6. Time estimate

- Setup + layout + 3D scene: about 1 h.
- Motion + polish: about 1 h.
- Checks + screenshots: about 20 min.
- Total: about 2 to 2.5 hours of work. No long renders.

## 7. Open questions (answer before the build)

1. Brand and text: keep "AURA — Light, shaped." or give your own?
2. Object: keep the ceramic sphere on wood (matches the probe film), or another product?
3. Dark page or light page?
4. Scope: hero only, or also one more section below (features, footer)?
