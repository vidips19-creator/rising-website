<script setup>
import { onMounted, onBeforeUnmount, ref } from 'vue'
import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

const wrap = ref(null)
const canvasHost = ref(null)
const progress = ref(0)
const temp = ref(34.2)
const activeIndex = ref(0)

const stages = [
  { from: 0, to: 0.25, tag: 'Flight-ready architecture', title: 'Engineered for orbit.', body: 'Fully assembled flight board: compute, power and shielding in one stack.' },
  { from: 0.25, to: 0.6, tag: 'Rad-tol custom shielding', title: 'Shield and heatsink lift off.', body: 'The radiation shield and thermal plate separate to expose the compute layer.' },
  { from: 0.6, to: 1.01, tag: 'Space-grade compute core', title: 'FPGA and power chips.', body: 'Radiation-hardened FPGA, high-speed SerDes and power management on the base PCB.' },
]

let renderer, scene, camera, raf, resizeObs, clock
const parts = {}

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v))
const seg = (p, a, b) => clamp((p - a) / (b - a))
const ease = (t) => t * t * (3 - 2 * t)
const rngMaker = (seed) => { let s = seed; return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296 }

/* ---------------- procedural textures ---------------- */

function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas')
  c.width = w; c.height = h
  draw(c.getContext('2d'), w, h)
  const t = new THREE.CanvasTexture(c)
  if (srgb) t.colorSpace = THREE.SRGBColorSpace
  t.anisotropy = 8
  return t
}

function drawPCB(g, W, H, mode) {
  const C = mode === 'color'
    ? { base: '#0b3a2a', trace: '#17694c', pad: '#d4af37', hole: '#040605', silk: '#e9eee9', ring: '#c9a24a' }
    : { base: '#2c2c2c', trace: '#6a6a6a', pad: '#9a9a9a', hole: '#000000', silk: '#7a7a7a', ring: '#9a9a9a' }
  const r = rngMaker(7)
  g.fillStyle = C.base; g.fillRect(0, 0, W, H)
  if (mode === 'color') {
    for (let i = 0; i < 90000; i++) {
      g.fillStyle = r() > 0.5 ? 'rgba(255,255,255,0.025)' : 'rgba(0,0,0,0.05)'
      g.fillRect(r() * W, r() * H, 2, 2)
    }
  }
  g.lineCap = 'round'; g.lineJoin = 'round'
  g.strokeStyle = C.trace; g.lineWidth = 5

  const bus = (x1, y1, x2, y2, n, gap, xm) => {
    const dx = Math.sign(x2 - x1)
    const dy = Math.abs(y2 - y1)
    for (let i = 0; i < n; i++) {
      g.beginPath()
      g.moveTo(x1, y1 + i * gap)
      g.lineTo(xm, y1 + i * gap)
      g.lineTo(xm + dx * dy, y2 + i * gap)
      g.lineTo(x2, y2 + i * gap)
      g.stroke()
    }
  }
  bus(717, 470, 80, 300, 14, 14, 560)
  bus(717, 830, 80, 1050, 14, 14, 560)
  bus(1331, 470, 1850, 250, 16, 14, 1480)
  bus(1331, 830, 1850, 1100, 16, 14, 1480)
  for (let i = 0; i < 18; i++) { // short vertical runs above / below the FPGA
    const x = 760 + i * 30
    g.beginPath(); g.moveTo(x, 391); g.lineTo(x, 300 - (i % 4) * 20); g.lineTo(x + 40, 150); g.lineTo(x + 40, 60); g.stroke()
    g.beginPath(); g.moveTo(x, 1009); g.lineTo(x, 1100 + (i % 4) * 20); g.lineTo(x + 40, 1250); g.lineTo(x + 40, 1300); g.stroke()
  }

  // vias
  for (let i = 0; i < 260; i++) {
    const x = 60 + r() * (W - 120), y = 60 + r() * (H - 120)
    if (x > 700 && x < 1350 && y > 370 && y < 1030) continue
    g.fillStyle = C.ring; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill()
    g.fillStyle = C.hole; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill()
  }

  // mounting holes
  ;[[110, 110], [1938, 110], [110, 1290], [1938, 1290]].forEach(([x, y]) => {
    g.fillStyle = C.ring; g.beginPath(); g.arc(x, y, 34, 0, 7); g.fill()
    g.fillStyle = C.hole; g.beginPath(); g.arc(x, y, 20, 0, 7); g.fill()
  })

  // edge fingers
  for (let x = 300; x < 1750; x += 42) { g.fillStyle = C.pad; g.fillRect(x, 1335, 24, 65) }

  // silkscreen
  g.strokeStyle = C.silk; g.fillStyle = C.silk; g.lineWidth = 3
  g.strokeRect(700, 380, 648, 640)
  ;[288, 700, 1112].forEach((y) => g.strokeRect(146, y - 125, 240, 250))
  g.strokeRect(1835, 270, 180, 860)
  g.font = 'bold 34px monospace'
  g.fillText('U1', 712, 362)
  g.fillText('U2', 150, 140); g.fillText('U3', 150, 552); g.fillText('U4', 150, 964)
  g.fillText('J1', 1850, 252)
  g.fillText('RC-FLT-01  REV B', 140, 1262)
  g.fillText('RISINGCOMPUTE', 1500, 1262)
  g.font = 'bold 22px monospace'
  g.fillText('+3V3', 1520, 700); g.fillText('GND', 1520, 740)
}

function makeBrushed() {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#b4b4b4'; g.fillRect(0, 0, w, h)
    const r = rngMaker(3)
    for (let i = 0; i < 2800; i++) {
      const y = r() * h, x = r() * w, l = 60 + r() * 300
      g.strokeStyle = r() > 0.5 ? `rgba(255,255,255,${0.05 + r() * 0.1})` : `rgba(0,0,0,${0.05 + r() * 0.1})`
      g.lineWidth = 1
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y); g.stroke()
    }
  })
}

function makeLabel(lines, cw, ch, fontPx, color) {
  return canvasTex(cw, ch, (g) => {
    g.clearRect(0, 0, cw, ch)
    g.fillStyle = color
    g.font = `600 ${fontPx}px monospace`
    lines.forEach((t, i) => g.fillText(t, cw * 0.14, ch * 0.28 + i * fontPx * 1.5))
    g.beginPath(); g.arc(cw * 0.08, ch * 0.09, fontPx * 0.35, 0, 7); g.fill()
  })
}

function labelPlane(tex, w, d, y) {
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(w, d),
    new THREE.MeshStandardMaterial({
      map: tex, transparent: true, roughness: 0.5, metalness: 0,
      depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2,
    })
  )
  m.rotation.x = -Math.PI / 2
  m.position.y = y
  m.userData.noShadow = true
  return m
}

/* ---------------- scene ---------------- */

function build() {
  const w = canvasHost.value.clientWidth
  const h = canvasHost.value.clientHeight

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  renderer.setSize(w, h)
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.05
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  canvasHost.value.appendChild(renderer.domElement)

  scene = new THREE.Scene()
  const pmrem = new THREE.PMREMGenerator(renderer)
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
  scene.environmentIntensity = 0.75

  camera = new THREE.PerspectiveCamera(30, w / h, 0.1, 100)
  clock = new THREE.Clock()

  const key = new THREE.DirectionalLight(0xffffff, 2.4)
  key.position.set(4, 10, 6)
  key.castShadow = true
  key.shadow.mapSize.set(2048, 2048)
  key.shadow.camera.left = -8; key.shadow.camera.right = 8
  key.shadow.camera.top = 8; key.shadow.camera.bottom = -8
  key.shadow.camera.near = 1; key.shadow.camera.far = 30
  key.shadow.bias = -0.0005
  key.shadow.radius = 4
  scene.add(key)

  const rim = new THREE.PointLight(0x38d9ff, 30, 25)
  rim.position.set(-5, 3, -4)
  scene.add(rim)

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: 0.4 }))
  floor.rotation.x = -Math.PI / 2
  floor.position.y = -1.0
  floor.receiveShadow = true
  scene.add(floor)

  const brushed = makeBrushed()
  brushed.wrapS = brushed.wrapT = THREE.RepeatWrapping

  const mat = {
    pcbTop: new THREE.MeshPhysicalMaterial({
      map: canvasTex(2048, 1400, (g, W, H) => drawPCB(g, W, H, 'color')),
      bumpMap: canvasTex(2048, 1400, (g, W, H) => drawPCB(g, W, H, 'bump'), false),
      bumpScale: 2, roughness: 0.42, metalness: 0.1, clearcoat: 0.6, clearcoatRoughness: 0.3,
    }),
    pcbSide: new THREE.MeshStandardMaterial({ color: 0x4a5130, roughness: 0.7 }),
    pcbBottom: new THREE.MeshStandardMaterial({ color: 0x0a3022, roughness: 0.5 }),
    epoxy: new THREE.MeshStandardMaterial({ color: 0x0f0f12, roughness: 0.55, metalness: 0 }),
    ceramic: new THREE.MeshStandardMaterial({ color: 0x22262e, roughness: 0.4, metalness: 0.2 }),
    nickel: new THREE.MeshStandardMaterial({ color: 0xc4c8ce, metalness: 1, roughness: 0.32, map: brushed, bumpMap: brushed, bumpScale: 0.6 }),
    alu: new THREE.MeshStandardMaterial({ color: 0xcdd2da, metalness: 1, roughness: 0.28, map: brushed, bumpMap: brushed, bumpScale: 0.4 }),
    gunmetal: new THREE.MeshStandardMaterial({ color: 0x59606b, metalness: 1, roughness: 0.38, map: brushed, bumpMap: brushed, bumpScale: 0.8 }),
    steel: new THREE.MeshStandardMaterial({ color: 0x30343b, metalness: 1, roughness: 0.35 }),
    gold: new THREE.MeshStandardMaterial({ color: 0xd4af37, metalness: 1, roughness: 0.22 }),
    inductor: new THREE.MeshStandardMaterial({ color: 0x6d737c, metalness: 0.9, roughness: 0.45 }),
    tantalum: new THREE.MeshStandardMaterial({ color: 0xc27a1a, metalness: 0.1, roughness: 0.5 }),
    pad: new THREE.MeshStandardMaterial({ color: 0x8fa2b4, roughness: 0.9, metalness: 0 }),
  }

  const rb = (w, h, d, m, rad = 0.02) => new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, rad), m)
  const bx = (w, h, d, m) => new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m)

  const root = new THREE.Group()
  scene.add(root)
  parts.root = root

  /* ---- base board ---- */
  const board = new THREE.Group()
  const pcb = new THREE.Mesh(new THREE.BoxGeometry(5, 0.16, 3.4), [mat.pcbSide, mat.pcbSide, mat.pcbTop, mat.pcbBottom, mat.pcbSide, mat.pcbSide])
  board.add(pcb)
  const TOP = 0.08

  // SMD passives (instanced)
  const N = 130
  const bodies = new THREE.InstancedMesh(new THREE.BoxGeometry(0.11, 0.05, 0.06), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6 }), N)
  const capsA = new THREE.InstancedMesh(new THREE.BoxGeometry(0.022, 0.052, 0.062), mat.nickel, N)
  const capsB = new THREE.InstancedMesh(new THREE.BoxGeometry(0.022, 0.052, 0.062), mat.nickel, N)
  const r = rngMaker(21)
  const tints = [0x4a3626, 0x1a1a1c, 0x3a4048, 0x5a4630]
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), tmp = new THREE.Matrix4()
  for (let i = 0; i < N; i++) {
    let x, z
    do { x = (r() - 0.5) * 4.6; z = (r() - 0.5) * 3.0 } while (
      (Math.abs(x) < 1.15 && Math.abs(z) < 1.15) || x < -1.5 || x > 1.85 || (x > 1.05 && Math.abs(z) > 0.6)
    )
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), r() > 0.5 ? 0 : Math.PI / 2)
    m4.compose(new THREE.Vector3(x, TOP + 0.025, z), q, new THREE.Vector3(1, 1, 1))
    bodies.setMatrixAt(i, m4)
    bodies.setColorAt(i, new THREE.Color(tints[Math.floor(r() * tints.length)]))
    capsA.setMatrixAt(i, tmp.copy(m4).multiply(new THREE.Matrix4().makeTranslation(0.044, 0, 0)))
    capsB.setMatrixAt(i, tmp.copy(m4).multiply(new THREE.Matrix4().makeTranslation(-0.044, 0, 0)))
  }
  board.add(bodies, capsA, capsB)

  // header connector
  const housing = rb(0.35, 0.2, 2.0, mat.epoxy, 0.015)
  housing.position.set(2.2, TOP + 0.1, 0)
  board.add(housing)
  const pins = new THREE.InstancedMesh(new THREE.BoxGeometry(0.03, 0.32, 0.03), mat.gold, 40)
  let pi = 0
  for (const dx of [-0.08, 0.08]) {
    for (let k = 0; k < 20; k++) {
      m4.makeTranslation(2.2 + dx, TOP + 0.16, -0.95 + k * 0.1)
      pins.setMatrixAt(pi++, m4)
    }
  }
  board.add(pins)

  // status LEDs
  const led = (x, z, col) => {
    const l = bx(0.09, 0.04, 0.05, new THREE.MeshStandardMaterial({ color: 0x0a1a10, emissive: col, emissiveIntensity: 2.5, roughness: 0.3 }))
    l.position.set(x, TOP + 0.02, z)
    return l
  }
  board.add(led(1.0, 1.45, 0x22ff88), led(1.18, 1.45, 0xffb020))

  root.add(board)
  parts.board = board

  /* ---- FPGA ---- */
  const fpga = new THREE.Group()
  const sub = rb(1.6, 0.06, 1.6, mat.ceramic, 0.02); sub.position.y = 0.03
  const lid = rb(1.3, 0.09, 1.3, mat.nickel, 0.03); lid.position.y = 0.105
  fpga.add(sub, lid)
  fpga.add(labelPlane(makeLabel(['RC-RT4G', 'RAD-TOL FPGA', 'LOT 2611  KU', 'RISINGCOMPUTE'], 512, 512, 36, '#2a2d33'), 1.2, 1.2, 0.152))
  const dot = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.004, 24), mat.gold)
  dot.position.set(-0.7, 0.062, -0.7)
  fpga.add(dot)
  fpga.position.y = TOP
  root.add(fpga)
  parts.fpga = fpga

  /* ---- power management ---- */
  const power = new THREE.Group()
  const qfnTex = makeLabel(['RC-PMU', '3V3 / 1V0', 'A2611'], 256, 256, 28, '#b9bec6')
  ;[-1.0, 0, 1.0].forEach((z) => {
    const c = rb(0.55, 0.1, 0.55, mat.epoxy, 0.012); c.position.set(-1.85, 0.05, z)
    power.add(c)
    power.add(labelPlane(qfnTex, 0.5, 0.5, 0.102)).position.set(-1.85, 0.102, z)
  })
  ;[-0.5, 0.5].forEach((z) => {
    const ind = rb(0.4, 0.25, 0.4, mat.inductor, 0.03); ind.position.set(-1.15, 0.125, z)
    power.add(ind)
  })
  ;[-0.9, 0.9].forEach((z) => {
    const t = rb(0.4, 0.15, 0.25, mat.tantalum, 0.02); t.position.set(1.45, 0.075, z)
    const stripe = bx(0.05, 0.152, 0.252, mat.epoxy); stripe.position.set(1.3, 0.075, z)
    power.add(t, stripe)
  })
  power.position.y = TOP
  root.add(power)
  parts.power = power

  /* ---- thermal pad + heatsink ---- */
  const heat = new THREE.Group()
  const gap = rb(1.4, 0.04, 1.4, mat.pad, 0.01); gap.position.y = 0.25
  const base = rb(1.9, 0.1, 1.9, mat.alu, 0.02); base.position.y = 0.32
  heat.add(gap, base)
  for (let i = 0; i < 12; i++) {
    const fin = bx(0.06, 0.55, 1.8, mat.alu)
    fin.position.set(-0.825 + i * 0.15, 0.645, 0)
    heat.add(fin)
  }
  root.add(heat)
  parts.heat = heat

  /* ---- radiation shield ---- */
  const shield = new THREE.Group()
  const plate = rb(4.4, 0.1, 3.0, mat.gunmetal, 0.04); plate.position.y = 1.05
  shield.add(plate)
  shield.add(labelPlane(makeLabel(['RAD-TOL SHIELD', 'Ta/Al LAMINATE  2.0 mm', 'RC-FLT-01 / SH-A'], 1024, 704, 44, '#cfd5dd'), 4.0, 2.75, 1.102))
  ;[[-2.05, -1.38], [2.05, -1.38], [-2.05, 1.38], [2.05, 1.38]].forEach(([x, z]) => {
    const head = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.05, 6), mat.steel)
    head.position.set(x, 1.125, z)
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.0, 20), mat.nickel)
    post.position.set(x, 0.58, z)
    shield.add(head, post)
  })
  root.add(shield)
  parts.shield = shield

  root.traverse((o) => {
    if (o.isMesh && !o.userData.noShadow) { o.castShadow = true; o.receiveShadow = true }
  })
  parts.heat.traverse((o) => { if (o.isMesh) o.receiveShadow = true })
}

function update(p) {
  const { board, fpga, power, heat, shield, root } = parts
  if (!root) return
  const lift = ease(seg(p, 0.25, 0.6))
  const core = ease(seg(p, 0.6, 0.9))
  const t = clock.getElapsedTime()

  shield.position.y = lift * 3.0
  heat.position.y = lift * 1.8
  fpga.position.y = 0.08 + core * 0.95
  power.position.y = 0.08 + core * 0.55
  board.position.y = -core * 0.2

  root.rotation.y = -0.5 + p * 0.8 + Math.sin(t * 0.4) * 0.03

  const dist = 0.78 + lift * 0.22
  camera.position.set(7.5 * dist, 5.2 * dist + lift * 0.8, 10.5 * dist)
  camera.lookAt(0, 0.5 + lift * 1.3, 0)
}

function onScroll() {
  const el = wrap.value
  if (!el) return
  const rect = el.getBoundingClientRect()
  const total = el.offsetHeight - window.innerHeight
  progress.value = clamp(-rect.top / total)
  activeIndex.value = stages.findIndex((s) => progress.value >= s.from && progress.value < s.to)
  if (activeIndex.value < 0) activeIndex.value = stages.length - 1
  temp.value = +(34.2 + progress.value * 6).toFixed(1)
}

function loop() {
  update(progress.value)
  renderer.render(scene, camera)
  raf = requestAnimationFrame(loop)
}

function resize() {
  if (!renderer) return
  const w = canvasHost.value.clientWidth
  const h = canvasHost.value.clientHeight
  renderer.setSize(w, h)
  camera.aspect = w / h
  camera.updateProjectionMatrix()
}

onMounted(() => {
  build()
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
  resizeObs = new ResizeObserver(resize)
  resizeObs.observe(canvasHost.value)
  loop()
})

onBeforeUnmount(() => {
  window.removeEventListener('scroll', onScroll)
  resizeObs && resizeObs.disconnect()
  cancelAnimationFrame(raf)
  if (renderer) {
    renderer.dispose()
    renderer.domElement.remove()
  }
})
</script>

<template>
  <section ref="wrap" class="hw">
    <div class="hw__sticky">
      <div class="hw__grid"></div>

      <div class="hw__text">
        <p class="hw__tag">{{ stages[activeIndex].tag }}</p>
        <h2>{{ stages[activeIndex].title }}</h2>
        <p class="hw__body">{{ stages[activeIndex].body }}</p>

        <dl class="hw__hud">
          <div><dt>Status</dt><dd class="ok">Telemetry locked</dd></div>
          <div><dt>Core temp</dt><dd>{{ temp }}°C</dd></div>
          <div><dt>FPGA</dt><dd class="ok">Active</dd></div>
          <div><dt>Assembly</dt><dd>{{ Math.round(progress * 100) }}% exploded</dd></div>
        </dl>
      </div>

      <div ref="canvasHost" class="hw__canvas"></div>
    </div>
  </section>
</template>

<style scoped>
.hw { position: relative; height: 400vh; background: #030712; }
.hw__sticky {
  position: sticky; top: 0; height: 100vh; overflow: hidden;
  display: grid; grid-template-columns: minmax(280px, 420px) 1fr;
  align-items: center; gap: 2rem; padding: 0 clamp(1rem, 5vw, 4rem);
}
.hw__grid {
  position: absolute; inset: 0; pointer-events: none;
  background-image:
    linear-gradient(rgba(0, 229, 255, 0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 229, 255, 0.05) 1px, transparent 1px);
  background-size: 48px 48px;
}
.hw__text { position: relative; z-index: 2; color: #e6edf7; }
.hw__tag { color: #00e5ff; font-size: 0.85rem; letter-spacing: 0.04em; margin: 0 0 0.75rem; }
.hw__text h2 { font-size: clamp(1.8rem, 3.4vw, 2.8rem); line-height: 1.1; margin: 0 0 1rem; }
.hw__body { color: #94a3b8; line-height: 1.7; max-width: 380px; margin: 0 0 2rem; }
.hw__hud { display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem 1.5rem; margin: 0; max-width: 380px; }
.hw__hud div { border-left: 2px solid rgba(0, 229, 255, 0.4); padding-left: 0.75rem; }
.hw__hud dt { font-size: 0.72rem; color: #64748b; }
.hw__hud dd { margin: 0.15rem 0 0; font-family: ui-monospace, Menlo, monospace; font-size: 0.9rem; }
.hw__hud .ok { color: #34d399; }
.hw__canvas { position: relative; z-index: 1; width: 100%; height: 100%; min-height: 360px; }

@media (max-width: 860px) {
  .hw__sticky { grid-template-columns: 1fr; grid-template-rows: auto 1fr; align-items: start; padding-top: 5rem; }
  .hw__canvas { min-height: 320px; }
}
@media (prefers-reduced-motion: reduce) {
  .hw { height: 250vh; }
}
</style>