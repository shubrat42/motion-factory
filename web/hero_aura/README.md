# AURA hero — landing page hero animation

One hero screen (the first screen a visitor sees) for a made-up product,
AURA: a sculptural ceramic table light. Plain HTML + CSS + JS.
GSAP drives the motion. Three.js draws the 3D orb.

## Run it

From the project root:

```
python3 -m http.server 8000
```

Open <http://localhost:8000/web/hero_aura/>.

Do not open `index.html` with `file://` — ES modules need a local server.

## URL params

| Param | What it does |
|-------|--------------|
| `?t=1.2` | Freeze at time t (seconds) for stills: no loop, no parallax. |
| `?debug=1` | Show a small FPS counter (top left). |

## Files

| File | Job |
|------|-----|
| `index.html` | Page markup: nav, hero, footer band. |
| `style.css` | Layout, type, colors. All colors and sizes are CSS variables at the top. |
| `scene.js` | Three.js scene: table, backdrop, orb, brass collar, halo, key light, bloom, camera. |
| `main.js` | All DOM motion: GSAP intro timeline, scroll fade, pointer tilt, CTA press, stills. |
| `copy.md` | Every piece of text on the page. |
| `vendor/` | GSAP 3.15.1 (gsap + ScrollTrigger) and Three.js 0.188.0 (+ a few addons). Pinned copy from npm. |
| `stills/` | Check screenshots: t=0 / 1.2 / 2.4 desktop, mobile, final. |
| `PLAN.md` | The plan and time line. |
| `PROMPT.md` | The build prompt. |

## Motion (seconds)

- 0.0–0.5: eyebrow fades in.
- 0.1–1.1: headline lines "Light," / "shaped." rise out of a mask.
- 0.5–1.0: sub-line fades up. 0.62–1.1: button and link fade up.
- 0.4–1.6: 3D orb fades in and settles (scale 0.94 -> 1.02 -> 1.0).
- 0.0–2.4: warm key light sweeps left to right across the table.
- 2.4+: light halo breathes (5 s), key light sways (7.5 s), camera drifts (9 s).
- Pointer: text and orb tilt a little, max 4 degrees.
- Scroll: hero fades and the orb drifts back.
- Reduced motion (`prefers-reduced-motion`): final state only, no loop, no parallax.

## Change the text or colors

- Text: edit `copy.md`, then `index.html`.
- Colors: the `:root` variables at the top of `style.css`.
- Light and object: constants at the top of `scene.js`, materials in `createScene`.

## Notes

- The orb is a sphere, so a turn around its axis is invisible. The "object turns"
  part of the plan is done as a slow camera drift (about 6 degrees) instead.
- Vendor libraries are copied from `node_modules`. To update: `npm install gsap three`
  (Node in `tools/node/bin`), then copy the same files again.
