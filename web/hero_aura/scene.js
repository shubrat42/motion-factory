// AURA hero — Three.js scene. Every moving value is a function of time t (seconds).
// Intro: object fades and settles (0.4–1.6 s), key light sweeps left to right (0–2.4 s).
// After 2.4 s: ambient loop (light breathes, camera drifts a few degrees).
// Pointer parallax and scroll drift are passed in from main.js.

import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const INTRO_END = 2.4;
const KEY_Y = 6.6;
const KEY_Z = 1.8;
const KEY_X0 = -7.6;
const KEY_X1 = 5.6;
const CAM_BASE = new THREE.Vector3(0, 1.62, 9.8);
const CAM_LOOK = new THREE.Vector3(0, 1.0, 0);

const clamp01 = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, u) => a + (b - a) * u;
const easeOutCubic = (u) => 1 - Math.pow(1 - u, 3);
const easeInOutCubic = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const easeInOutSine = (u) => 0.5 - 0.5 * Math.cos(Math.PI * u);
const smoothstep = (a, b, x) => {
  const u = clamp01((x - a) / (b - a));
  return u * u * (3 - 2 * u);
};

// Deterministic wood grain drawn on a canvas (no image files).
function makeWoodTexture() {
  const size = 1024;
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  const g = c.getContext('2d');
  let s = 0xa17a2026;
  const rand = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);

  const base = g.createLinearGradient(0, 0, 0, size);
  base.addColorStop(0, '#5f4130');
  base.addColorStop(0.5, '#57392a');
  base.addColorStop(1, '#634433');
  g.fillStyle = base;
  g.fillRect(0, 0, size, size);

  // long wavy grain lines along x
  for (let i = 0; i < 620; i++) {
    const y0 = rand() * size;
    const amp = 1.5 + rand() * 7;
    const len = 260 + rand() * 700;
    const phase = rand() * Math.PI * 2;
    const dark = rand() < 0.58;
    g.strokeStyle = dark
      ? `rgba(34, 19, 11, ${0.06 + rand() * 0.2})`
      : `rgba(176, 128, 86, ${0.04 + rand() * 0.12})`;
    g.lineWidth = 0.6 + rand() * 2.0;
    g.beginPath();
    for (let x = 0; x <= size; x += 16) {
      const y =
        y0 +
        Math.sin((x / len) * Math.PI * 2 + phase) * amp +
        Math.sin((x / (len * 0.37)) * Math.PI * 2 + phase * 1.7) * amp * 0.35;
      if (x === 0) g.moveTo(x, y);
      else g.lineTo(x, y);
    }
    g.stroke();
  }

  // a few soft knots
  for (let i = 0; i < 3; i++) {
    const kx = rand() * size;
    const ky = rand() * size;
    for (let r = 4; r < 34; r += 4) {
      g.strokeStyle = `rgba(40, 24, 14, ${0.10 - r * 0.002})`;
      g.lineWidth = 1.2;
      g.beginPath();
      g.ellipse(kx, ky, r * 2.6, r, 0, 0, Math.PI * 2);
      g.stroke();
    }
  }

  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(5, 5);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

export function createScene(canvas) {
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    powerPreference: 'high-performance',
  });
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0f0d0c);
  scene.fog = new THREE.Fog(0x0f0d0c, 8.5, 17);

  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 60);
  camera.position.copy(CAM_BASE);
  camera.lookAt(CAM_LOOK);

  // soft studio fill for reflections only (low strength; the key light does the work)
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTex;
  scene.environmentIntensity = 0.28;
  pmrem.dispose();

  // ---------- lights ----------
  // one main light, from the side
  const key = new THREE.SpotLight(0xffc089, 195, 40, 0.62, 0.9, 1.7);
  key.position.set(KEY_X0, KEY_Y, KEY_Z);
  key.target.position.set(0, 0.9, 0.6);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.bias = -0.0006;
  key.shadow.normalBias = 0.02;
  key.shadow.radius = 5;
  key.shadow.camera.near = 1;
  key.shadow.camera.far = 25;
  scene.add(key, key.target);

  // cool rim light from the back right for shape
  const rim = new THREE.DirectionalLight(0x9fb6e8, 0.85);
  rim.position.set(4.5, 4.0, -4.5);
  scene.add(rim);

  // warm glow from under the orb onto the table
  const glowLight = new THREE.PointLight(0xff9a4a, 2.2, 3.2, 2);
  glowLight.position.set(0, 0.3, 0.35);
  scene.add(glowLight);

  // ---------- table and backdrop ----------
  const woodTex = makeWoodTexture();
  const table = new THREE.Mesh(
    new THREE.PlaneGeometry(34, 34),
    new THREE.MeshStandardMaterial({
      map: woodTex,
      bumpMap: woodTex,
      bumpScale: 0.012,
      roughness: 0.62,
      metalness: 0,
    })
  );
  table.rotation.x = -Math.PI / 2;
  table.receiveShadow = true;
  scene.add(table);

  // backdrop: a soft vertical gradient (drawn, no image file) so the wall is not a black void
  const bc = document.createElement('canvas');
  bc.width = 16;
  bc.height = 512;
  const bg2 = bc.getContext('2d');
  const bgrad = bg2.createLinearGradient(0, 0, 0, 512);
  bgrad.addColorStop(0.0, '#0c0a09');
  bgrad.addColorStop(0.55, '#211a15');
  bgrad.addColorStop(0.86, '#4a3a2e');
  bgrad.addColorStop(1.0, '#3a2c22');
  bg2.fillStyle = bgrad;
  bg2.fillRect(0, 0, 16, 512);
  const backdropTex = new THREE.CanvasTexture(bc);
  backdropTex.colorSpace = THREE.SRGBColorSpace;
  backdropTex.wrapS = THREE.RepeatWrapping;
  backdropTex.repeat.set(8, 1);
  const backdrop = new THREE.Mesh(
    new THREE.PlaneGeometry(44, 18),
    new THREE.MeshStandardMaterial({
      map: backdropTex,
      emissive: 0xffffff,
      emissiveMap: backdropTex,
      emissiveIntensity: 0.55,
      roughness: 0.96,
      metalness: 0,
    })
  );
  backdrop.position.set(0, 5.5, -7.2);
  backdrop.receiveShadow = true;
  scene.add(backdrop);

  // ---------- the lamp: ceramic orb + brass collar + warm halo on the table ----------
  const lamp = new THREE.Group();
  scene.add(lamp);

  const orbMat = new THREE.MeshPhysicalMaterial({
    color: 0x8f2c20,
    roughness: 0.5,
    metalness: 0,
    clearcoat: 0.28,
    clearcoatRoughness: 0.42,
    envMapIntensity: 0.6,
    transparent: true,
    opacity: 0,
  });
  const orb = new THREE.Mesh(new THREE.SphereGeometry(1, 96, 64), orbMat);
  orb.position.y = 1.0;
  orb.castShadow = true;
  orb.receiveShadow = true;
  lamp.add(orb);

  const brassMat = new THREE.MeshStandardMaterial({
    color: 0xc8925a,
    metalness: 1,
    roughness: 0.28,
    envMapIntensity: 1.1,
    transparent: true,
    opacity: 0,
  });
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.724, 0.04, 24, 120), brassMat);
  collar.rotation.x = Math.PI / 2;
  collar.position.y = 0.3;
  collar.castShadow = true;
  lamp.add(collar);

  // soft pool of warm light on the table around the orb (drawn radial gradient, no image file)
  const haloMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(1.0, 0.55, 0.24),
    transparent: true,
    opacity: 0,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
  });
  const hc = document.createElement('canvas');
  hc.width = hc.height = 256;
  const hg = hc.getContext('2d');
  const grad = hg.createRadialGradient(128, 128, 0, 128, 128, 128);
  grad.addColorStop(0.0, 'rgba(255, 196, 130, 0.85)');
  grad.addColorStop(0.28, 'rgba(255, 150, 70, 0.42)');
  grad.addColorStop(0.6, 'rgba(220, 110, 40, 0.12)');
  grad.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
  hg.fillStyle = grad;
  hg.fillRect(0, 0, 256, 256);
  const haloTex = new THREE.CanvasTexture(hc);
  const halo = new THREE.Mesh(
    new THREE.PlaneGeometry(3.6, 3.6),
    haloMat.clone()
  );
  halo.material.map = haloTex;
  halo.rotation.x = -Math.PI / 2;
  halo.position.set(0, 0.008, 0.25);
  lamp.add(halo);
  const haloMatFinal = halo.material;

  // ---------- bloom ----------
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(1280, 720), 0.28, 0.5, 0.9);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());

  let pixelRatio = Math.min(window.devicePixelRatio || 1, 1.5);

  function setSize(w, h) {
    if (!w || !h) return;
    camera.aspect = w / h;
    // portrait: widen the view so the orb fits
    camera.fov = camera.aspect < 1 ? lerp(30, 40, clamp01(1 - camera.aspect)) : 30;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(pixelRatio);
    renderer.setSize(w, h, false);
    composer.setPixelRatio(pixelRatio);
    composer.setSize(w, h);
    bloom.resolution.set(w * pixelRatio, h * pixelRatio);
  }

  // state written by render(t, ...)
  function render(t, opts = {}) {
    const nx = opts.nx || 0;
    const ny = opts.ny || 0;
    const scroll = opts.scroll || 0;

    // --- intro: object scale and fade (0.4–1.6 s) ---
    const appear = smoothstep(0.4, 1.0, t);
    const scale =
      t < 1.1
        ? lerp(0.94, 1.02, easeOutCubic(clamp01((t - 0.4) / 0.7)))
        : lerp(1.02, 1.0, easeInOutCubic(clamp01((t - 1.1) / 0.5)));
    orb.scale.setScalar(scale);
    orb.position.y = 1.0 * scale;
    collar.scale.setScalar(scale);
    collar.position.y = 0.3 * scale;
    halo.scale.setScalar(scale);
    orbMat.opacity = appear;
    brassMat.opacity = appear;
    orb.castShadow = appear > 0.02;
    collar.castShadow = appear > 0.02;

    // --- intro: key light sweeps left to right (0–2.4 s), then sways a little ---
    const u = easeInOutSine(clamp01(t / INTRO_END));
    key.position.x = lerp(KEY_X0, KEY_X1, u);

    // --- ambient loop after 2.4 s ---
    const a = Math.max(0, t - INTRO_END);
    const breath = 0.5 - 0.5 * Math.cos((2 * Math.PI * a) / 5.0); // 5 s period
    const glow = 0.8 + 0.34 * breath;
    haloMatFinal.opacity = 0.5 * appear * glow;
    glowLight.intensity = 2.2 * glow * appear;
    haloMatFinal.color.setRGB(1.0, 0.55, 0.24).multiplyScalar(glow);
    key.position.y = KEY_Y + 0.18 * Math.sin((2 * Math.PI * a) / 7.5);
    const orbit = 0.1 * Math.sin((2 * Math.PI * a) / 9.0); // slow camera drift, ~6 degrees

    // --- pointer parallax (only after the intro) ---
    const w = smoothstep(1.8, 2.6, t);
    lamp.rotation.x = ny * 0.035 * w;
    lamp.rotation.z = -nx * 0.03 * w;

    // --- camera: orbit + pointer + scroll drift back ---
    camera.position.set(
      CAM_BASE.x + orbit + nx * 0.38 * w,
      CAM_BASE.y - ny * 0.12 * w,
      CAM_BASE.z + scroll * 1.5
    );
    camera.lookAt(CAM_LOOK.x + nx * 0.06 * w, CAM_LOOK.y + scroll * 0.12, CAM_LOOK.z);

    composer.render();
  }

  // lower the pixel ratio once if frames are slow
  let slowFrames = 0;
  let sampled = 0;
  function noteFrame(dt) {
    sampled++;
    if (dt > 24) slowFrames++;
    if (sampled === 90) {
      if (slowFrames > 30 && pixelRatio > 1) {
        pixelRatio = 1;
        setSize(canvas.clientWidth, canvas.clientHeight);
      }
      sampled = 0;
      slowFrames = 0;
    }
  }

  return { setSize, render, noteFrame };
}
