// AURA hero — all DOM motion. GSAP timeline for the intro, then a small rAF loop
// that drives time for both the DOM timeline and the 3D scene.
//
// URL params:
//   ?t=1.2   freeze at time t (seconds) for stills. No loop, no parallax.
//   ?debug=1 show a small FPS counter.

import { createScene } from './scene.js';

const INTRO = 2.4;
const qs = new URLSearchParams(location.search);
const freeze = qs.has('t') ? Math.max(0, parseFloat(qs.get('t')) || 0) : null;
const debug = qs.has('debug');
const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

gsap.registerPlugin(ScrollTrigger);

const hero = document.querySelector('.hero');
const heroInner = document.querySelector('.hero__inner');
const heroCanvas = document.querySelector('.hero__canvas');
const heroCopy = document.querySelector('.hero__copy');
const canvas = document.getElementById('scene');
const cta = document.querySelector('.cta');

// ---------- 3D ----------
const scene = createScene(canvas);
const wrap = document.getElementById('hero-canvas');
function resize() {
  scene.setSize(wrap.clientWidth, wrap.clientHeight);
}
resize();
new ResizeObserver(resize).observe(wrap);

// ---------- DOM intro timeline (paused; time is set by hand each frame) ----------
const lines = gsap.utils.toArray('.line__in');
gsap.set('.eyebrow', { opacity: 0 });
gsap.set(lines, { yPercent: 112 });
gsap.set(['.hero__sub', '.hero__cta'], { y: 18, opacity: 0 });
gsap.set('.hero__cue', { opacity: 0 });

const intro = gsap.timeline({ paused: true, defaults: { ease: 'power3.out' } });
intro
  .to('.eyebrow', { opacity: 1, duration: 0.45, ease: 'power2.out' }, 0.05)
  .to(lines, { yPercent: 0, duration: 0.8, stagger: 0.12 }, 0.1)
  .to('.hero__sub', { y: 0, opacity: 1, duration: 0.5 }, 0.5)
  .to('.hero__cta', { y: 0, opacity: 1, duration: 0.48 }, 0.62)
  .to('.hero__cue', { opacity: 1, duration: 0.4, ease: 'power2.out' }, 0.95)
  .to({}, { duration: 0.001 }, INTRO - 0.001); // timeline length = INTRO

// ---------- CTA press feedback ----------
cta.addEventListener('pointerdown', () => {
  gsap.to(cta, { scale: 0.965, duration: 0.12, ease: 'power2.out', overwrite: 'auto' });
});
['pointerup', 'pointerleave', 'pointercancel'].forEach((ev) =>
  cta.addEventListener(ev, () => {
    gsap.to(cta, { scale: 1, duration: 0.35, ease: 'back.out(3)', overwrite: 'auto' });
  })
);

// ---------- stills / reduced motion / live ----------
function renderStill(t) {
  intro.time(Math.min(t, INTRO));
  scene.render(t, { nx: 0, ny: 0, scroll: 0 });
}

if (freeze !== null) {
  // frozen still for screenshots
  const go = () => renderStill(freeze);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(go);
  else go();
  window.addEventListener('resize', () => requestAnimationFrame(go));
  window.__ready = true;
} else if (reduced) {
  // final state, no loop, no parallax
  intro.progress(1);
  scene.render(INTRO, { nx: 0, ny: 0, scroll: 0 });
  window.addEventListener('resize', () => requestAnimationFrame(() => renderStill(INTRO)));
} else {
  // live motion
  ScrollTrigger.defaults({ invalidateOnRefresh: true });

  // scroll: the hero fades and the 3D drifts back 60 px
  gsap.to(heroInner, {
    opacity: 0.1,
    y: -36,
    ease: 'none',
    scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom 40%', scrub: 0.4 },
  });
  gsap.to(heroCanvas, {
    y: 60,
    ease: 'none',
    scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom 40%', scrub: 0.4 },
  });

  // pointer (smoothed)
  let tx = 0, ty = 0, nx = 0, ny = 0;
  window.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch') return;
    tx = (e.clientX / window.innerWidth) * 2 - 1;
    ty = (e.clientY / window.innerHeight) * 2 - 1;
  });

  // optional FPS counter
  let fpsEl = null;
  let fpsFrames = 0, fpsT = performance.now();
  if (debug) {
    fpsEl = document.createElement('div');
    fpsEl.id = 'fps';
    fpsEl.textContent = '-- fps';
    document.body.appendChild(fpsEl);
  }

  let last = performance.now();
  const t0 = last;

  function frame(now) {
    const dt = now - last;
    last = now;
    const t = (now - t0) / 1000;

    intro.time(Math.min(t, INTRO));
    scene.noteFrame(dt);

    nx += (tx - nx) * 0.07;
    ny += (ty - ny) * 0.07;

    const scroll = gsap.utils.clamp(0, 1, window.scrollY / ((hero.clientHeight || window.innerHeight) * 0.75));
    scene.render(t, { nx, ny, scroll });

    // text tilt with the pointer (after the intro)
    const w = gsap.utils.clamp(0, 1, (t - 1.8) / 0.8);
    if (w > 0) {
      heroCopy.style.transform = `translate3d(${(nx * 8 * w).toFixed(2)}px, ${(ny * 6 * w).toFixed(2)}px, 0)`;
    }

    if (fpsEl) {
      fpsFrames++;
      if (now - fpsT >= 500) {
        fpsEl.textContent = Math.round((fpsFrames * 1000) / (now - fpsT)) + ' fps';
        fpsFrames = 0;
        fpsT = now;
      }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
