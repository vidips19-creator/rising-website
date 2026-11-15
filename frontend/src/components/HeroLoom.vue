<template>
  <section ref="journey" class="journey" :class="{ nogl }">
    <div class="stage">
      <canvas ref="canvas" aria-hidden="true"></canvas>
    </div>

    <div class="beats">
      <div class="beat">
        <div class="container">
          <div class="copy">
            <h1>In the age of the powerloom, buy the handwoven.</h1>
            <p>
              RisingCompute weaves RTL and flight software by hand, one line at a time,
              for satellites, defence electronics and robotics.
            </p>
            <div class="row">
              <RouterLink class="btn btn--primary" to="/contact">Start an evaluation</RouterLink>
              <RouterLink class="btn btn--ghost" to="/products">See what we weave</RouterLink>
            </div>
          </div>
        </div>
      </div>

      <div class="beat beat--label">
        <div class="container">
          <!-- Set like the label sewn into a garment: the one light surface on the page. -->
          <div class="label">
            <h2>Would you fly ₹2,000 of AI-generated flight software on a ₹3 crore satellite?</h2>
            <p>
              Generated code is cheap, plentiful, and has never been anywhere. Ours has run
              on five-plus flight packages and spacecraft in orbit.
            </p>
            <RouterLink class="btn btn--ink" to="/about">Meet the weavers</RouterLink>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, onBeforeUnmount, ref } from 'vue'
import * as THREE from 'three'

// A plain-weave cloth, drawn thread by thread, that turns into a circuit board
// as the page scrolls. Every thread is a tube whose shape is computed in the
// vertex shader from one number: how far it sits past the "conversion front".
// Behind the front it is yarn (slubby, interlaced, billowing); past it, the
// same thread lies flat as a copper trace, or thins to nothing.

const S = 0.2            // thread pitch
const R = 0.058          // yarn radius
const W = 16             // cloth width  (a, world X) — the direction it converts in
const D = 9.2            // cloth depth  (b, world Z)
const KEEP_EVERY = 3     // one thread in three survives as a trace
const BG = 0x0a0f2c

const journey = ref(null)
const canvas = ref(null)
const nogl = ref(false)
let stop = () => {}

const hash = (n) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453
  return x - Math.floor(x)
}
const sstep = (a, b, x) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)))
  return t * t * (3 - 2 * t)
}
const clamp01 = (x) => Math.min(1, Math.max(0, x))

// Shared by the shader (as GLSL below) and the JS that places pads and chips.
const frontAt = (b, front, time) =>
  front + 0.55 * Math.sin(b * 0.8 + time * 0.25) + 0.25 * Math.sin(b * 2.1 - time * 0.18)
const jogAt = (t, rnd, axis) => {
  const span = axis ? 6 : 3.5
  const t0 = -span + 2 * span * rnd
  const dir = hash(rnd * 71) > 0.5 ? 1 : -1
  const back = hash(rnd * 131) > 0.5 ? 1 : 0
  return dir * S * (clamp01((t - t0) / S) - back * clamp01((t - t0 - 1.4) / S))
}

const VERT = /* glsl */ `
  uniform float uTime, uFront, uS, uR;
  attribute vec3 aInfo;            // axis (0 warp, 1 weft), random, keep
  varying vec3 vN;
  varying float vC, vUnd, vAlong, vTheta, vAxis, vRnd, vKeep, vDepth, vLine;

  float hash(float n) { return fract(sin(n * 127.1 + 311.7) * 43758.5453); }
  float frontAt(float b) {
    return uFront + 0.55 * sin(b * 0.8 + uTime * 0.25) + 0.25 * sin(b * 2.1 - uTime * 0.18);
  }
  float wave(float a, float b) {
    return 0.34 * sin(a * 0.7 + uTime * 0.55) * cos(b * 0.5 + uTime * 0.35)
         + 0.16 * sin(a * 1.7 - uTime * 0.7 + b * 1.1)
         + 0.5 * smoothstep(-2.0, -8.0, a) * sin(b * 0.6 + uTime * 0.45);
  }

  void main() {
    float t = position.x, th = position.y, line = position.z;
    float axis = aInfo.x, rnd = aInfo.y, keep = aInfo.z;
    float a = mix(line, t, axis);
    float b = mix(t, line, axis);

    float d = a - frontAt(b);
    float c1 = smoothstep(-2.4, -0.2, d);   // cloth settles flat
    float c2 = smoothstep(-0.5, 0.9, d);    // yarn becomes trace

    // Plain weave: each thread goes over one, under one, opposite to its neighbour.
    float und = cos(3.14159265 * (t + line) / uS) * (axis < 0.5 ? 1.0 : -1.0);
    float h = und * uR * 0.8 * (1.0 - c2)
            + wave(a, b) * (1.0 - c1)
            + c2 * (axis < 0.5 ? 0.02 : -0.02);   // two board layers

    // Hand-spun wobble on the cloth side; 45-degree routing jogs on the board side.
    float span = axis < 0.5 ? 3.5 : 6.0;
    float t0 = -span + 2.0 * span * rnd;
    float dir = hash(rnd * 71.0) > 0.5 ? 1.0 : -1.0;
    float back = step(0.5, hash(rnd * 131.0));
    float jog = dir * uS * (clamp((t - t0) / uS, 0.0, 1.0) - back * clamp((t - t0 - 1.4) / uS, 0.0, 1.0));
    float lateral = (1.0 - c2) * 0.03 * sin(t * 2.7 + rnd * 40.0) + c2 * keep * jog;
    a += (1.0 - axis) * lateral;
    b += axis * lateral;

    float r = uR * (1.0 + 0.22 * sin(t * 4.3 + rnd * 60.0) * (1.0 - c2));   // slubs
    r *= mix(1.0, keep * 0.72, c2);
    vec2 ring = vec2(cos(th), sin(th) * mix(1.0, 0.3, c2));
    vec3 off = axis < 0.5 ? vec3(ring.x, ring.y, 0.0) : vec3(0.0, ring.y, ring.x);
    vec3 nrm = axis < 0.5 ? vec3(cos(th), sin(th), 0.0) : vec3(0.0, sin(th), cos(th));
    nrm.y *= mix(1.0, 2.5, c2);

    vec4 mv = modelViewMatrix * vec4(vec3(a, h, b) + off * r, 1.0);
    gl_Position = projectionMatrix * mv;

    vN = normalize(nrm);
    vC = c2; vUnd = und; vAlong = t; vTheta = th;
    vAxis = axis; vRnd = rnd; vKeep = keep; vDepth = -mv.z; vLine = line;
  }
`

const FRAG = /* glsl */ `
  precision highp float;
  uniform float uTime, uFogNear, uFogFar, uS;
  uniform vec3 uBg, uKora, uIndigo, uMadder, uGold, uCopper, uSignal;
  varying vec3 vN;
  varying float vC, vUnd, vAlong, vTheta, vAxis, vRnd, vKeep, vDepth, vLine;

  void main() {
    vec3 L = normalize(vec3(0.35, 1.0, 0.45));
    float diff = 0.5 + 0.5 * max(dot(normalize(vN), L), 0.0);

    // Yarn: undyed cotton, with indigo bands both ways (a check) and the odd madder-red end.
    vec3 yarn = uKora;
    if (fract(vLine / (uS * 14.0) + 0.1) < 0.24) yarn = uIndigo;
    if (vRnd > 0.95) yarn = uMadder;
    float ply = 0.86 + 0.14 * sin(vAlong * 95.0 + vTheta * 3.0);       // twist
    float under = mix(0.42, 1.0, smoothstep(-1.0, 0.6, vUnd));          // shade the under-pass
    vec3 cloth = yarn * diff * ply * under;

    // Trace: gold on the top layer, duller copper below, a signal running along it.
    vec3 metal = vAxis < 0.5 ? uGold : uCopper;
    float spec = pow(max(dot(normalize(vN), normalize(vec3(-0.2, 1.0, 0.3))), 0.0), 24.0);
    vec3 trace = metal * (0.78 + 0.22 * diff) + spec * 0.2;
    float p = fract(vAlong * 0.11 - uTime * (0.09 + 0.08 * vRnd) + vRnd * 9.0);
    float pulse = smoothstep(0.035, 0.0, abs(p - 0.5)) * step(0.45, fract(vRnd * 17.0));
    trace += uSignal * pulse * 1.6;

    vec3 col = mix(cloth, trace, vC);
    float fog = smoothstep(uFogNear, uFogFar, vDepth);
    gl_FragColor = vec4(mix(col, uBg, fog), 1.0);
    #include <colorspace_fragment>
  }
`

function buildThreads() {
  const pos = [], info = [], idx = []
  const RAD = 8
  let base = 0
  const add = (axis, line, len, n) => {
    const rnd = hash(line * 13.7 + axis * 91.3)
    const k = Math.round(line / S)
    const keep = ((k % KEEP_EVERY) + KEEP_EVERY) % KEEP_EVERY === 0 ? 1 : 0
    const segs = Math.round(len / S) * 5
    for (let i = 0; i <= segs; i++) {
      const t = -len / 2 + (len * i) / segs
      for (let j = 0; j < RAD; j++) {
        pos.push(t, (j / RAD) * Math.PI * 2, line)
        info.push(axis, rnd, keep)
      }
    }
    for (let i = 0; i < segs; i++) {
      for (let j = 0; j < RAD; j++) {
        const a = base + i * RAD + j
        const b = base + i * RAD + ((j + 1) % RAD)
        const c = a + RAD, d = b + RAD
        idx.push(a, c, b, b, c, d)
      }
    }
    base += (segs + 1) * RAD
    n.push({ line, rnd, keep })
  }
  const warp = [], weft = []
  for (let i = 0; i <= Math.round(W / S); i++) add(0, -W / 2 + i * S, D, warp)
  for (let j = 0; j <= Math.round(D / S); j++) add(1, -D / 2 + j * S, W, weft)

  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3))
  g.setAttribute('aInfo', new THREE.Float32BufferAttribute(info, 3))
  g.setIndex(idx)
  return { geometry: g, warp, weft }
}

onMounted(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
  let renderer
  try {
    renderer = new THREE.WebGLRenderer({ canvas: canvas.value, antialias: true, powerPreference: 'high-performance' })
  } catch (e) {
    nogl.value = true
    return
  }
  const scene = new THREE.Scene()
  scene.background = new THREE.Color(BG)
  scene.fog = new THREE.Fog(BG, 8.5, 13.6)
  const cam = new THREE.PerspectiveCamera(34, 1, 0.1, 60)

  scene.add(new THREE.AmbientLight(0xaab4e8, 1.1))
  const key = new THREE.DirectionalLight(0xfff1d6, 2.2)
  key.position.set(3, 8, 4)
  scene.add(key)

  const uniforms = {
    uTime: { value: 0 }, uFront: { value: 2 }, uS: { value: S }, uR: { value: R },
    uFogNear: { value: scene.fog.near }, uFogFar: { value: scene.fog.far },
    uBg: { value: new THREE.Color(BG) },
    uKora: { value: new THREE.Color(0xe9dfc9) },
    uIndigo: { value: new THREE.Color(0x3048a8) },
    uMadder: { value: new THREE.Color(0xc8452f) },
    uGold: { value: new THREE.Color(0xe3b04b) },
    uCopper: { value: new THREE.Color(0xa86a38) },
    uSignal: { value: new THREE.Color(0x4fe6ff) },
  }
  const { geometry, warp, weft } = buildThreads()
  const cloth = new THREE.Mesh(
    geometry,
    new THREE.ShaderMaterial({ uniforms, vertexShader: VERT, fragmentShader: FRAG })
  )
  cloth.frustumCulled = false
  scene.add(cloth)

  // Vias where a surviving warp trace crosses a surviving weft trace.
  const gold = new THREE.MeshBasicMaterial({ color: 0xf0c467 })
  const padSpots = []
  warp.filter((w) => w.keep).forEach((w) => {
    weft.filter((f) => f.keep).forEach((f) => {
      if (hash(w.line * 7.3 + f.line * 3.1) > 0.3) return
      const jw = jogAt(f.line, w.rnd, 0), jf = jogAt(w.line, f.rnd, 1)
      // Skip crossings that land mid-jog; the pad would sit off both traces.
      if (Math.abs(jw) % S > 0.01 || Math.abs(jf) % S > 0.01) return
      padSpots.push({ a: w.line + jw, b: f.line + jf })
    })
  })
  const padGeo = new THREE.CylinderGeometry(0.075, 0.075, 0.03, 20)
  const pads = new THREE.InstancedMesh(padGeo, gold, padSpots.length)
  pads.frustumCulled = false
  scene.add(pads)

  // Packages the traces run into. Each appears once the front has passed it.
  const chipBody = new THREE.MeshStandardMaterial({ color: 0x0c1024, roughness: 0.45, metalness: 0.2 })
  const chipInset = new THREE.MeshStandardMaterial({ color: 0x1a2147, roughness: 0.6 })
  const chips = [
    { a: 4.4, b: -0.8, n: 6 }, { a: 0.6, b: 1.6, n: 5 }, { a: -3.4, b: -0.4, n: 7 }, { a: 6.6, b: 2.4, n: 4 },
  ].map(({ a, b, n }) => {
    const g = new THREE.Group()
    const side = n * S + 0.1
    const body = new THREE.Mesh(new THREE.BoxGeometry(side, 0.12, side), chipBody)
    body.position.y = 0.1
    const inset = new THREE.Mesh(new THREE.BoxGeometry(side * 0.62, 0.02, side * 0.62), chipInset)
    inset.position.y = 0.165
    const dot = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.02, 16), gold)
    dot.position.set(-side / 2 + 0.12, 0.165, side / 2 - 0.12)
    g.add(body, inset, dot)
    const pinGeo = new THREE.BoxGeometry(0.07, 0.035, 0.16)
    for (let i = 0; i < n; i++) {
      const o = -side / 2 + 0.15 + i * S
      ;[[o, -side / 2 - 0.04, 0], [o, side / 2 + 0.04, 0], [-side / 2 - 0.04, o, 1], [side / 2 + 0.04, o, 1]].forEach(([x, z, turn]) => {
        const pin = new THREE.Mesh(pinGeo, gold)
        pin.position.set(x, 0.04, z)
        if (turn) pin.rotation.y = Math.PI / 2
        g.add(pin)
      })
    }
    g.position.set(a, 0, b)
    scene.add(g)
    return { g, a, b }
  })

  // Pointer sway, scroll progress, resize.
  let tx = 0, ty = 0, mx = 0, my = 0
  const onMove = (e) => {
    tx = e.clientX / innerWidth - 0.5
    ty = e.clientY / innerHeight - 0.5
  }
  let prog = 0, sm = 0, visible = true
  const onScroll = () => {
    const r = journey.value.getBoundingClientRect()
    prog = clamp01(-r.top / Math.max(1, journey.value.offsetHeight - innerHeight))
    visible = r.bottom > 0 && r.top < innerHeight
  }
  let wide = true
  const resize = () => {
    const w = canvas.value.clientWidth, h = canvas.value.clientHeight
    wide = w > 820
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75))
    renderer.setSize(w, h, false)
    cam.aspect = w / h
    cam.updateProjectionMatrix()
    onScroll()
  }
  addEventListener('pointermove', onMove, { passive: true })
  addEventListener('scroll', onScroll, { passive: true })
  addEventListener('resize', resize)
  resize()

  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), p = new THREE.Vector3()
  let raf = 0
  const frame = (now) => {
    raf = requestAnimationFrame(frame)
    if (!visible) return
    const time = reduce ? 0 : now / 1000
    sm = reduce ? prog : sm + (prog - sm) * 0.07
    mx += (tx - mx) * 0.04
    my += (ty - my) * 0.04

    // The front starts right of centre (mostly cloth) and sweeps left as you scroll.
    const front = (wide ? 2.4 : 0.8) - sm * (wide ? 8.6 : 6.4)
    uniforms.uTime.value = time
    uniforms.uFront.value = front

    // Looking down across the cloth; aimed above it so the weave sits in the
    // lower part of the frame and leaves the headline clear.
    if (wide) {
      cam.position.set(-0.6 + mx * 0.6, 4.3 - my * 0.3, 8.6)
      cam.lookAt(0.4, 2.15, 0)
    } else {
      cam.position.set(mx * 0.3, 5.2, 10.2)
      cam.lookAt(0.2, 2.5, 0)
    }

    const conv = (a, b) => sstep(-0.5, 0.9, a - frontAt(b, front, time))
    padSpots.forEach((s, i) => {
      const c = conv(s.a, s.b)
      p.set(s.a, 0.03, s.b)
      sc.set(c, c, c)
      pads.setMatrixAt(i, m.compose(p, q, sc))
    })
    pads.instanceMatrix.needsUpdate = true
    chips.forEach(({ g, a, b }) => {
      const c = sstep(0.2, 1, conv(a - 0.6, b))
      g.visible = c > 0.01
      g.scale.set(1, c, 1)
    })

    renderer.render(scene, cam)
  }
  raf = requestAnimationFrame(frame)

  stop = () => {
    cancelAnimationFrame(raf)
    removeEventListener('pointermove', onMove)
    removeEventListener('scroll', onScroll)
    removeEventListener('resize', resize)
    geometry.dispose()
    padGeo.dispose()
    renderer.dispose()
  }
})

onBeforeUnmount(() => stop())
</script>

<style scoped>
/* Two beats over one pinned scene. Scrolling through the section drives the
   conversion front from "mostly cloth" to "mostly circuit". */
.journey { position: relative; height: 200vh; background: var(--color-deep); }
.stage { position: sticky; top: var(--nav-height); height: calc(100vh - var(--nav-height)); overflow: hidden; }
canvas { display: block; width: 100%; height: 100%; }

/* No WebGL: a flat weave, drawn in CSS, stands in for the scene. */
.journey.nogl canvas { display: none; }
.journey.nogl .stage {
  background:
    linear-gradient(180deg, var(--color-deep) 35%, transparent),
    repeating-linear-gradient(90deg, rgba(233, 223, 201, 0.5) 0 3px, transparent 3px 9px),
    repeating-linear-gradient(0deg, rgba(58, 85, 184, 0.7) 0 3px, transparent 3px 9px),
    var(--color-deep);
}

.beats { position: absolute; inset: 0 0 auto 0; z-index: 2; pointer-events: none; }
.beat { height: 100vh; padding-top: clamp(var(--space-7), 9vh, var(--space-9)); }
.beat--label { height: 100vh; padding-top: 12vh; }

.copy { max-width: 760px; }
.copy h1 {
  font-size: clamp(2.5rem, 6.2vw, 5rem);
  line-height: 1.02;
  max-width: 13ch;
  margin: 0;
}
.copy p {
  font-size: var(--text-lg);
  line-height: 1.5;
  margin: var(--space-5) 0 0;
  max-width: 40ch;
}
.row { display: flex; flex-wrap: wrap; gap: var(--space-3); margin-top: var(--space-6); pointer-events: auto; }
.row .btn--ghost { background: var(--color-deep); }

.label {
  pointer-events: auto;
  max-width: 560px;
  padding: var(--space-6);
  background: var(--color-kora);
  color: var(--color-ink);
  /* Stitching: a dashed line set in from the edge, like a sewn-in label. */
  outline: 1px dashed rgba(26, 19, 5, 0.45);
  outline-offset: -10px;
}
.label h2 {
  color: var(--color-ink);
  font-size: clamp(var(--text-xl), 3.2vw, var(--text-3xl));
  line-height: 1.12;
  margin: 0;
}
.label p { color: #453c2c; font-size: var(--text-md); margin: var(--space-4) 0 var(--space-5); }

@media (max-width: 820px) {
  .beat { padding-top: var(--space-6); }
  .beat--label { padding-top: 10vh; }
  .copy p { font-size: var(--text-md); }
  .label { padding: var(--space-5); }
}
</style>
