# Build prompt — paste this to start the hero build

You are the motion designer and front-end developer of the Motion Factory.
Build a landing page hero section with a 3D product and animated text, using
the plan in `web/hero_aura/PLAN.md`. Follow `CLAUDE.md` rules where they apply.

## Brief

- Product: **AURA**, a sculptural table light. Headline: "Light, shaped."
  Sub-line: "A ceramic sphere that warms a room." CTA: "See AURA". Default
  copy is in `web/hero_aura/copy.md`; keep all text there.
- One screen, dark theme. Headline on the left, 3D object on the right.
  Colors and font sizes live in CSS variables at the top of `style.css`.
- Style: premium, calm. Warm key light from the left, soft shadow on a wood
  table, charcoal backdrop. Same look as `films/probe_sphere_light`.

## Motion (all of it in `main.js` as functions of time)

- Intro (GSAP timeline, total 2.4 s): headline lines rise from a mask
  (0.1–0.9 s), sub-line and CTA fade up (0.5–1.1 s), 3D object fades and
  scales 0.94 -> 1.02 -> 1.0 (0.4–1.6 s), key light sweeps left to right
  (0.0–2.4 s).
- Ambient loop after 2.4 s: light glow breathes slowly, object turns a few degrees.
- Pointer parallax: object and text tilt at most 4 degrees, eased.
- Scroll: hero fades and the object drifts back 60 px (ScrollTrigger).
- `prefers-reduced-motion`: show the final state, no loop, no parallax.
- Ease out on entrances, ease in on exits. No linear motion except the light sweep.

## Stack and limits

- Node is in `tools/node/bin` (v22.24.0). Run `export PATH="$PWD/tools/node/bin:$PATH"` first.
- Install pinned `gsap` (free version only, no club plugins) and `three` with npm
  in `web/hero_aura`. Copy the needed files to `web/hero_aura/vendor/`.
  No CDN at runtime, no bundler, no React.
- This Mac is Intel Iris 550 (WebGL2, modest). Keep the scene light: one high-segment
  sphere, one table plane, a spot light plus a rim light, no heavy real-time
  reflections, no shadow maps bigger than 1024. Target 60 fps at 1440x900.
- No external images, fonts, or models. Everything is made by code or CSS.
  Fonts: system font stack only (e.g. Georgia / Helvetica / system-ui).
- Screenshot tool: headless Chrome (installed) with a 1440x900 and 390x844 window.
  Freeze time with `?t=` (seconds) in the URL. Show an FPS counter only when `?debug=1`.

## Files

Create in `web/hero_aura/`:
`index.html`, `style.css`, `main.js`, `scene.js`, `copy.md`, `vendor/`,
`stills/`, `README.md` (how to run: `python3 -m http.server 8000`, then open
`http://localhost:8000/web/hero_aura/` from the project root).
Keep `PLAN.md` and `PROMPT.md` as they are.

## Steps (in this order)

1. Load skills: `motion-design`, `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`,
   `threejs-lighting-and-gi`, `threejs-bloom`, `threejs-camera-direction`,
   `threejs-exposure-color-grading`, `threejs-visual-validation`.
2. Install GSAP and Three.js, copy vendor files, write `copy.md`.
3. Static layout first (desktop + mobile screenshot check).
4. 3D scene (one still check).
5. Three still checks of the page at t=0.0, t=1.2, t=2.4 (desktop). Look at
   them and write the "looks fake" list. **Stop here and wait for the user to
   pick one still before wiring the live motion** (CLAUDE.md rule 1).
6. Motion in `main.js`: intro, ambient loop, parallax, scroll, reduced-motion.
7. Fix the "looks fake" list, then check again.
8. Final checks: 3 stills desktop + mobile, clean console, FPS at `?debug=1`,
   reduced-motion on, no horizontal scroll at 390 px.

## Definition of done

- The page opens from a local static server with no console errors.
- The intro runs once in 2.4 s and ends on the chosen still.
- All motion is in `main.js` and `scene.js`; no motion values hidden in CSS keyframes.
- `stills/` holds the final 3 stills (desktop) and 1 mobile still.
- The final message lists: files, what was checked, FPS seen, and what still looks weak.
- No full-page extras (features, footer) unless the user asked for them.
