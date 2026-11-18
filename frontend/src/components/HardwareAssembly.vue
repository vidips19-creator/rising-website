<script setup>
import { onMounted, onBeforeUnmount, ref, computed } from 'vue'
import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js'
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js'
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js'

/* ------------------------------------------------------------------
   Copy for the three stages. Text in [ brackets ] is placeholder:
   replace it with real part numbers, sizes and interface lists.
------------------------------------------------------------------- */
const stages = [
  {
    kicker: '01 · The brain', title: 'Main processor',
    head: 'Main processor', sub: 'Rad-tolerant FPGA SoC',
    lines: ['Hosts AI inference, crypto and comms IP cores', '[ add part number and logic resources ]'],
    accent: '#4fe3d0', anchor: 'cpu',
  },
  {
    kicker: '02 · Memory', title: 'Memory',
    head: 'Memory', sub: 'Working memory and boot storage',
    lines: ['[ add memory type and size ]', '[ add boot storage ]'],
    accent: '#4fe3d0', anchor: 'mem',
  },
  {
    kicker: '03 · Connectivity', title: 'Connectivity',
    head: 'Connectivity', sub: 'Interfaces to the rest of the payload',
    lines: ['SpaceWire and CAN', 'Ethernet RJ45', '[ list connectors and interface ICs ]'],
    accent: '#ff5c93', anchor: 'conn',
  },
]
const BOUNDS = [0, 0.3, 0.64, 1]

const wrap = ref(null)
const canvasHost = ref(null)
const progress = ref(0)
const stageIdx = ref(0)
const enter = ref(0)
const compact = ref(false)
const card = ref({ op: 0, x: 0, y: 0, ax: 0, ay: 0 })

const cardStyle = computed(() =>
  compact.value ? { opacity: card.value.op } : { opacity: card.value.op, transform: `translate(${card.value.x}px, ${card.value.y}px)` }
)
const leadPts = computed(() => {
  const c = card.value
  return `${c.ax},${c.ay} ${c.x},${c.ay} ${c.x},${c.y + 16}`
})

let renderer, composer, scene, camera, raf, resizeObs, io, clock
let running = false, isMobile = false, reduceMotion = false, texScale = 1
let cpuMat, boardMat
const drops = []
const anchors = {
  cpu: new THREE.Vector3(0, 0.25, 0.3),
  mem: new THREE.Vector3(1.45, 0.2, 0.1),
  conn: new THREE.Vector3(2.5, 0.5, 1.35),
}

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v))
const seg = (p, a, b) => clamp((p - a) / (b - a))
const ease = (t) => t * t * (3 - 2 * t)
const rngMaker = (seed) => { let s = seed; return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296 }

/* ------------------------------------------------------------------
   Board layout, in world units. Board is 6.4 x 5.6, top surface y = 0.06
------------------------------------------------------------------- */
const U = 320 // texture pixels per world unit
const tx = (x) => (x + 3.2) * U
const tz = (z) => (z + 2.8) * U
const TOP = 0.06

const FP = {
  cpu: { x: 0, z: 0.3, w: 1.9, d: 1.9 },
  m: [
    { x: 1.55, z: -0.4, w: 0.8, d: 0.7 },
    { x: 1.4, z: 0.55, w: 0.85, d: 0.7 },
    { x: -0.85, z: 1.8, w: 0.95, d: 0.7 },
    { x: 0.2, z: 1.8, w: 0.95, d: 0.7 },
    { x: 1.25, z: 1.8, w: 0.95, d: 0.7 },
  ],
  header: { x: -2.78, z: -0.1, w: 0.55, d: 3.5 },
  cube: { x: -1.95, z: -2.05, w: 0.95, d: 0.85 },
  lilac: { x: 0.55, z: -2.1, w: 0.5, d: 0.45 },
  rj45: { x: 2.5, z: 1.35, w: 1.3, d: 1.3 },
  usb: { x: 2.55, z: -0.2, w: 0.8, d: 0.8 },
  logo: { x: 2.2, z: -2.0, w: 1.3, d: 0.8 },
}

const PINK = [
  [[-2.4, -1.9], [-2.4, -1.1], [-1.8, -0.5], [-1.2, -0.5], [-0.95, -0.3]],
  [[-2.3, 1.3], [-1.8, 1.3], [-1.3, 0.8], [-1.0, 0.8]],
  [[-0.4, -0.7], [-0.4, -1.5], [0.2, -1.9], [1.2, -1.9]],
  [[1.9, 0.1], [2.1, 0.1], [2.4, 0.4], [2.4, 0.7]],
]
const MINT = []
for (let i = 0; i < 8; i++) {
  const z = -0.5 + i * 0.2, j = i % 2 ? 0.05 : -0.05
  MINT.push([[0.95, z], [1.0, z], [1.06, z + j], [1.15, z + j]])
}
for (let i = 0; i < 8; i++) {
  const x = -0.8 + i * 0.22
  MINT.push([[x, 1.25], [x, 1.32], [x + 0.05, 1.38], [x + 0.05, 1.45]])
}

function paintBoard(g, mode) {
  const base = mode === 'base'
  const r = rngMaker(11)
  g.fillStyle = base ? '#07090d' : '#000'
  g.fillRect(0, 0, 2048, 1792)
  g.lineCap = 'round'; g.lineJoin = 'round'
  const path = (pts) => {
    g.beginPath()
    pts.forEach(([x, z], i) => (i ? g.lineTo(tx(x), tz(z)) : g.moveTo(tx(x), tz(z))))
    g.stroke()
  }

  if (!base) {
    g.lineWidth = 4
    g.strokeStyle = '#ff5c93'; PINK.forEach(path)
    g.strokeStyle = '#58f2c8'; MINT.forEach(path)
    return
  }

  // faint copper under the glowing routes
  g.strokeStyle = '#151c23'; g.lineWidth = 7
  PINK.concat(MINT).forEach(path)

  const blocks = [FP.cpu, ...FP.m, FP.header, FP.cube, FP.lilac, FP.rj45, FP.usb, FP.logo]
  const inBlock = (x, z, pad = 0.12) =>
    blocks.some((f) => Math.abs(x - f.x) < f.w / 2 + pad && Math.abs(z - f.z) < f.d / 2 + pad)

  // silkscreen outlines
  g.strokeStyle = '#c4ccd6'; g.fillStyle = '#c4ccd6'; g.lineWidth = 3
  const rect = (f, inset = 0) =>
    g.strokeRect(tx(f.x - f.w / 2 + inset), tz(f.z - f.d / 2 + inset), (f.w - 2 * inset) * U, (f.d - 2 * inset) * U)
  ;[FP.cpu, ...FP.m, FP.cube, FP.lilac, FP.rj45, FP.usb].forEach((f) => rect(f))
  rect(FP.header); rect(FP.header, 0.1)
  for (let k = 0; k < 30; k++) {
    for (const dx of [-0.1, 0.1]) {
      g.beginPath(); g.arc(tx(FP.header.x + dx), tz(-1.75 + k * 0.115), 4, 0, 7); g.stroke()
    }
  }

  // mounting holes
  ;[[-3.0, -2.6], [3.0, -2.6], [-3.0, 2.6], [3.0, 2.6], [0, -2.6], [0, 2.6]].forEach(([x, z]) => {
    g.fillStyle = '#000'; g.beginPath(); g.arc(tx(x), tz(z), 16, 0, 7); g.fill()
    g.strokeStyle = '#8f9aa6'; g.lineWidth = 3; g.beginPath(); g.arc(tx(x), tz(z), 22, 0, 7); g.stroke()
  })

  // reference designators and small footprints
  g.fillStyle = 'rgba(205,213,223,0.9)'; g.strokeStyle = '#aeb8c4'; g.lineWidth = 2
  const kinds = ['C', 'R', 'U', 'L', 'TP', 'D', 'Q', 'REG_']
  g.font = 'bold 17px monospace'
  for (let i = 0; i < 170; i++) {
    const x = (r() - 0.5) * 6.0, z = (r() - 0.5) * 5.2
    if (inBlock(x, z)) continue
    g.save(); g.translate(tx(x), tz(z))
    if (r() > 0.6) g.rotate(-Math.PI / 2)
    g.fillText(kinds[Math.floor(r() * kinds.length)] + Math.floor(1 + r() * 180), 0, 0)
    g.restore()
  }
  for (let i = 0; i < 240; i++) {
    const x = (r() - 0.5) * 6.0, z = (r() - 0.5) * 5.2
    if (inBlock(x, z, 0.05)) continue
    const horiz = r() > 0.5
    g.strokeRect(tx(x), tz(z), horiz ? 28 : 15, horiz ? 15 : 28)
  }

  // main designators
  g.font = 'bold 28px monospace'; g.fillStyle = '#e1e7ee'
  g.fillText('U1', tx(-0.95), tz(-0.72))
  g.fillText('J1', tx(-3.0), tz(-1.95))
  g.fillText('J4', tx(1.9), tz(0.65))
  FP.m.forEach((f, i) => g.fillText('U' + (i + 2), tx(f.x - f.w / 2), tz(f.z - f.d / 2) - 8))

  // logo block
  const L = FP.logo
  g.lineWidth = 3; g.strokeStyle = '#d7dee6'; g.fillStyle = '#d7dee6'
  g.strokeRect(tx(L.x - 0.6), tz(L.z - 0.3), 0.55 * U, 0.6 * U)
  for (let k = 0; k < 6; k++) { g.fillRect(tx(L.x - 0.55), tz(L.z - 0.24) + k * 20, 0.45 * U, 7) }
  g.font = 'bold 46px sans-serif'
  'RISING'.split('').forEach((ch, i) => g.fillText(ch, tx(L.x) + 8 + i * 40, tz(L.z) + 16))
}

function canvasTex(draw, srgb = true) {
  const c = document.createElement('canvas')
  c.width = 2048 * texScale; c.height = 1792 * texScale
  const g = c.getContext('2d')
  g.scale(texScale, texScale)
  draw(g)
  const t = new THREE.CanvasTexture(c)
  if (srgb) t.colorSpace = THREE.SRGBColorSpace
  t.anisotropy = 8
  return t
}

/* ------------------------------------------------------------------
   Scene
------------------------------------------------------------------- */
function build() {
  isMobile = window.matchMedia('(max-width: 860px)').matches
  reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  texScale = isMobile ? 0.5 : 1
  const w = canvasHost.value.clientWidth
  const h = canvasHost.value.clientHeight

  renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, isMobile ? 1.5 : 2))
  renderer.setSize(w, h)
  renderer.setClearColor(0x020409, 1)
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.0
  canvasHost.value.appendChild(renderer.domElement)

  scene = new THREE.Scene()
  const pmrem = new THREE.PMREMGenerator(renderer)
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
  scene.environmentIntensity = 0.35

  camera = new THREE.PerspectiveCamera(32, w / h, 0.1, 100)
  clock = new THREE.Clock()

  const key = new THREE.DirectionalLight(0xffffff, 1.4)
  key.position.set(-3, 7, 4)
  scene.add(key)
  const rim = new THREE.PointLight(0x4fe3d0, 25, 16)
  rim.position.set(4, 3, -3)
  scene.add(rim)

  // board
  const side = new THREE.MeshStandardMaterial({ color: 0x0a0c10, roughness: 0.7 })
  boardMat = new THREE.MeshPhysicalMaterial({
    map: canvasTex((g) => paintBoard(g, 'base')),
    emissiveMap: canvasTex((g) => paintBoard(g, 'glow')),
    emissive: 0xffffff, emissiveIntensity: 0.8,
    roughness: 0.5, metalness: 0.15, clearcoat: 0.5, clearcoatRoughness: 0.35,
  })
  const board = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.12, 5.6), [side, side, boardMat, side, side, side])
  scene.add(board)

  // main processor: starts as a teal highlight, ends as a black package
  cpuMat = new THREE.MeshStandardMaterial({ color: 0x3f8f99, emissive: 0x2fd0d8, emissiveIntensity: 0.5, roughness: 0.55, metalness: 0.2 })
  const cpu = new THREE.Mesh(new RoundedBoxGeometry(1.7, 0.16, 1.7, 3, 0.03), cpuMat)
  cpu.position.set(FP.cpu.x, TOP + 0.08, FP.cpu.z)
  scene.add(cpu)

  // parts that drop onto the board
  const add = ({ x, z, w: pw, h: ph, d, bright, dark, glow, a, b, sa, sb, base = 0.15, rad = 0.03 }) => {
    const mat = new THREE.MeshStandardMaterial({
      color: bright, emissive: glow, emissiveIntensity: 0, roughness: 0.4, metalness: 0.2, transparent: true, opacity: 0,
    })
    const m = new THREE.Mesh(new RoundedBoxGeometry(pw, ph, d, 3, rad), mat)
    const rest = TOP + ph / 2
    m.position.set(x, rest, z)
    m.visible = false
    scene.add(m)
    drops.push({ m, mat, rest, a, b, sa, sb, base, bright: new THREE.Color(bright), dark: new THREE.Color(dark) })
    return m
  }

  // memory (stage 2)
  const memColors = [[0xcfeff2, 0x1f3338], [0x5fa8b3, 0x1f3338], [0x6fb6c0, 0x1f3338], [0x6fb6c0, 0x1f3338], [0x6fb6c0, 0x1f3338]]
  const memSizes = [[0.6, 0.1, 0.5], [0.7, 0.1, 0.55], [0.8, 0.1, 0.55], [0.8, 0.1, 0.55], [0.8, 0.1, 0.55]]
  FP.m.forEach((f, i) => {
    add({
      x: f.x, z: f.z, w: memSizes[i][0], h: memSizes[i][1], d: memSizes[i][2],
      bright: memColors[i][0], dark: memColors[i][1], glow: 0x6ff0ff,
      a: 0.38 + i * 0.03, b: 0.5 + i * 0.03, sa: 0.64, sb: 0.82,
    })
  })

  // connectivity (stage 3)
  const teal = 0x2c6f7a, tealDark = 0x1d4a52
  add({ x: FP.header.x, z: FP.header.z, w: 0.4, h: 0.55, d: 3.2, bright: teal, dark: tealDark, glow: 0x5fd0e0, a: 0.66, b: 0.78, sa: 0.92, sb: 1 })
  add({ x: FP.cube.x, z: FP.cube.z, w: 0.8, h: 0.7, d: 0.7, bright: teal, dark: tealDark, glow: 0x5fd0e0, a: 0.7, b: 0.82, sa: 0.92, sb: 1 })
  add({ x: FP.lilac.x, z: FP.lilac.z, w: 0.35, h: 0.25, d: 0.35, bright: 0xa9a7e6, dark: 0x8d8bc4, glow: 0xb9b6ff, a: 0.74, b: 0.86, sa: 1, sb: 1 })
  add({ x: FP.rj45.x, z: FP.rj45.z, w: 1.1, h: 0.75, d: 1.1, bright: 0xdadee3, dark: 0xdadee3, glow: 0xdff6ff, a: 0.78, b: 0.9, sa: 1, sb: 1, rad: 0.04 })
  add({ x: FP.usb.x, z: FP.usb.z, w: 0.55, h: 0.35, d: 0.6, bright: 0xdadee3, dark: 0xdadee3, glow: 0xdff6ff, a: 0.82, b: 0.94, sa: 1, sb: 1, rad: 0.03 })

  // bloom for the glow, desktop only
  if (!isMobile) {
    const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 })
    composer = new EffectComposer(renderer, target)
    composer.setPixelRatio(renderer.getPixelRatio())
    composer.setSize(w, h)
    composer.addPass(new RenderPass(scene, camera))
    composer.addPass(new UnrealBloomPass(new THREE.Vector2(w, h), 0.7, 0.55, 0.9))
    composer.addPass(new OutputPass())
  }
}

/* ------------------------------------------------------------------
   Animation
------------------------------------------------------------------- */
const cTeal = new THREE.Color(0x3f8f99)
const cBlack = new THREE.Color(0x050607)
const KEYS = [
  [0.0, [1.9, 3.1, 3.9], [0.1, 0, 0.3]],
  [0.26, [1.6, 2.8, 3.5], [0.0, 0, 0.3]],
  [0.44, [3.0, 6.3, 6.8], [0.2, 0, 0.2]],
  [0.62, [2.4, 6.0, 7.0], [0.2, 0, 0.3]],
  [0.78, [-4.6, 5.0, 7.4], [0.4, 0.2, 0.0]],
  [1.0, [-4.0, 4.5, 6.6], [0.5, 0.2, 0.2]],
]
const vp = new THREE.Vector3(), vt = new THREE.Vector3(), va = new THREE.Vector3(), vb = new THREE.Vector3()

function placeCamera(p, t) {
  let i = 0
  while (i < KEYS.length - 2 && p > KEYS[i + 1][0]) i++
  const [p0, a0, b0] = KEYS[i]
  const [p1, a1, b1] = KEYS[i + 1]
  const k = ease(clamp((p - p0) / (p1 - p0)))
  vp.set(...a0).lerp(va.set(...a1), k)
  vt.set(...b0).lerp(vb.set(...b1), k)
  const fit = clamp(1.3 / camera.aspect, 1, 2.6)
  const dolly = 1 + (1 - enter.value) * 1.1
  vp.sub(vt).multiplyScalar(fit * dolly).add(vt)
  if (!reduceMotion) vp.x += Math.sin(t * 0.3) * 0.06
  camera.position.copy(vp)
  camera.lookAt(vt)
}

function update(p, t) {
  const ct = ease(seg(p, 0.22, 0.34))
  cpuMat.color.lerpColors(cTeal, cBlack, ct)
  cpuMat.roughness = 0.55 - ct * 0.25
  cpuMat.emissiveIntensity = (1 - ct) * (0.55 + (reduceMotion ? 0 : Math.sin(t * 2) * 0.12))

  boardMat.emissiveIntensity = 0.8 + 0.5 * ease(seg(p, 0.3, 0.6)) + (reduceMotion ? 0 : Math.sin(t * 1.5) * 0.08)

  for (const d of drops) {
    const k = seg(p, d.a, d.b)
    d.m.visible = k > 0
    if (k <= 0) continue
    d.m.position.y = d.rest + (1 - (1 - Math.pow(1 - k, 3))) * 2.4
    d.mat.opacity = clamp(k * 4)
    d.mat.color.lerpColors(d.bright, d.dark, seg(p, d.sa, d.sb))
    d.mat.emissive.copy(d.mat.color.clone().lerp(new THREE.Color(0x6ff0ff), 0.4))
    d.mat.emissiveIntensity = d.base + Math.max(0, Math.sin(Math.PI * clamp((k - 0.25) / 0.75))) * 2.6
  }
  placeCamera(p, t)
}

function updateHud() {
  const W = canvasHost.value.clientWidth
  const H = canvasHost.value.clientHeight
  compact.value = W < 860
  const p = progress.value
  const idx = stageIdx.value
  const a = anchors[stages[idx].anchor].clone().project(camera)
  const ax = (a.x * 0.5 + 0.5) * W
  const ay = (-a.y * 0.5 + 0.5) * H
  const s0 = BOUNDS[idx], s1 = BOUNDS[idx + 1]
  const l = (p - s0) / (s1 - s0)
  const fin = idx === 0 ? 1 : seg(l, 0.1, 0.3)
  const fout = idx === 2 ? 1 : 1 - seg(l, 0.82, 0.96)
  const x = clamp(ax + 70, 16, W - 260 - 16)
  const y = clamp(ay - 110, 70, H - 300)
  card.value = { op: fin * fout * enter.value, x, y, ax, ay }
}

function onScroll() {
  const el = wrap.value
  if (!el) return
  const rect = el.getBoundingClientRect()
  const total = el.offsetHeight - window.innerHeight
  progress.value = clamp(-rect.top / total)
  enter.value = ease(clamp((window.innerHeight - rect.top) / (window.innerHeight * 0.8)))
  const p = progress.value
  stageIdx.value = p < BOUNDS[1] ? 0 : p < BOUNDS[2] ? 1 : 2
}

function loop() {
  if (!running) return
  update(progress.value, clock.getElapsedTime())
  composer ? composer.render() : renderer.render(scene, camera)
  updateHud()
  raf = requestAnimationFrame(loop)
}
function start() { if (!running) { running = true; loop() } }
function stop() { running = false; cancelAnimationFrame(raf) }

function resize() {
  if (!renderer) return
  const w = canvasHost.value.clientWidth
  const h = canvasHost.value.clientHeight
  renderer.setSize(w, h)
  composer && composer.setSize(w, h)
  camera.aspect = w / h
  camera.updateProjectionMatrix()
}

onMounted(() => {
  build()
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
  resizeObs = new ResizeObserver(resize)
  resizeObs.observe(canvasHost.value)
  io = new IntersectionObserver(([e]) => (e.isIntersecting ? start() : stop()), { rootMargin: '100px' })
  io.observe(wrap.value)
})

onBeforeUnmount(() => {
  window.removeEventListener('scroll', onScroll)
  resizeObs && resizeObs.disconnect()
  io && io.disconnect()
  stop()
  composer && composer.dispose()
  if (renderer) {
    renderer.dispose()
    renderer.domElement.remove()
  }
})
</script>

<template>
  <div class="hw-wrap">
  <div class="hw__in" aria-hidden="true"></div>
  <section ref="wrap" class="hw">
    <div class="hw__sticky" :style="{ '--accent': stages[stageIdx].accent }">
      <div ref="canvasHost" class="hw__canvas" :style="{ opacity: enter }"></div>

      <p class="hw__cap" :style="{ opacity: enter }">RisingCompute edge compute platform</p>

      <svg v-if="!compact" class="hw__lead" aria-hidden="true">
        <g :opacity="card.op">
          <circle :cx="card.ax" :cy="card.ay" r="9" class="halo" />
          <circle :cx="card.ax" :cy="card.ay" r="3.5" class="dot" />
          <polyline :points="leadPts" class="line" />
        </g>
      </svg>

      <aside class="hw__card" :class="{ 'hw__card--compact': compact }" :style="cardStyle">
        <Transition name="swap" mode="out-in">
          <div :key="stageIdx">
            <p class="hw__card-kicker">{{ stages[stageIdx].kicker }}</p>
            <h3>{{ stages[stageIdx].head }}</h3>
            <p class="hw__card-sub">{{ stages[stageIdx].sub }}</p>
            <ul>
              <li v-for="l in stages[stageIdx].lines" :key="l">{{ l }}</li>
            </ul>
          </div>
        </Transition>
      </aside>

      <div class="hw__title" :style="{ opacity: enter }">
        <Transition name="swap" mode="out-in">
          <div :key="stageIdx">
            <p class="hw__kicker">{{ stages[stageIdx].kicker }}</p>
            <h2>{{ stages[stageIdx].title }}</h2>
          </div>
        </Transition>
      </div>

      <ol class="hw__rail" aria-hidden="true">
        <li v-for="(s, i) in stages" :key="s.title" :class="{ on: i === stageIdx }"></li>
      </ol>
    </div>
  </section>
  <div class="hw__out" aria-hidden="true"></div>
  </div>
</template>

<style scoped>
.hw-wrap { position: relative; }
/* fades the bottom of the Earth section into black, overlapping it */
.hw__in {
  position: relative; z-index: 2; height: 60vh; margin-top: -30vh; pointer-events: none;
  background: linear-gradient(to bottom, rgba(2, 4, 9, 0), rgba(2, 4, 9, 0.55) 45%, #020409 90%);
}
/* softens the exit into the next section */
.hw__out {
  position: relative; z-index: 2; height: 12vh; margin-bottom: -12vh; pointer-events: none;
  background: linear-gradient(to bottom, #020409, rgba(2, 4, 9, 0));
}
.hw { position: relative; height: 500vh; background: #020409; }
.hw__sticky { position: sticky; top: 0; height: 100vh; overflow: hidden; background: #020409; --accent: #4fe3d0; }
.hw__sticky::after {
  content: ''; position: absolute; left: 0; right: 0; bottom: 0; height: 38%; z-index: 2; pointer-events: none;
  background: linear-gradient(to bottom, transparent, rgba(2, 4, 9, 0.85));
}
.hw__canvas { position: absolute; inset: 0; z-index: 1; }
.hw__canvas :deep(canvas) { display: block; }

.hw__cap {
  position: absolute; z-index: 3; margin: 0; top: clamp(1rem, 2.5vw, 1.75rem); left: clamp(1rem, 3vw, 2.25rem);
  font: 700 0.72rem/1 ui-monospace, Menlo, monospace; letter-spacing: 0.14em; text-transform: uppercase; color: #e6edf7;
}

.hw__title { position: absolute; z-index: 3; left: clamp(1rem, 3vw, 2.25rem); bottom: clamp(1rem, 3vw, 2.25rem); pointer-events: none; }
.hw__kicker { margin: 0 0 0.6rem; font: 0.7rem/1 ui-monospace, Menlo, monospace; letter-spacing: 0.16em; text-transform: uppercase; color: #7f8da0; }
.hw__title h2 {
  margin: 0; color: #fff; font-weight: 800; text-transform: uppercase; letter-spacing: -0.01em; line-height: 0.95;
  font-size: clamp(2.2rem, 6vw, 5rem);
}

.hw__lead { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 3; pointer-events: none; overflow: visible; }
.hw__lead .line { fill: none; stroke: var(--accent); stroke-width: 1; stroke-opacity: 0.85; }
.hw__lead .dot { fill: var(--accent); }
.hw__lead .halo { fill: none; stroke: var(--accent); stroke-opacity: 0.35; }

.hw__card {
  position: absolute; z-index: 3; left: 0; top: 0; width: 260px; pointer-events: none;
  padding: 14px 16px; color: #e6edf7;
  background: rgba(5, 8, 14, 0.82); backdrop-filter: blur(8px);
  border-left: 2px solid var(--accent);
}
.hw__card--compact { top: auto; bottom: 7.5rem; left: 12px; right: 12px; width: auto; }
.hw__card-kicker { margin: 0 0 4px; font: 0.65rem/1 ui-monospace, Menlo, monospace; letter-spacing: 0.14em; text-transform: uppercase; color: var(--accent); }
.hw__card h3 { margin: 0 0 2px; font-size: 0.95rem; text-transform: uppercase; letter-spacing: 0.02em; }
.hw__card-sub { margin: 0 0 8px; font-size: 0.78rem; color: #94a3b8; }
.hw__card ul { margin: 0; padding: 0; list-style: none; display: grid; gap: 3px; }
.hw__card li { font: 0.74rem/1.45 ui-monospace, Menlo, monospace; color: #b7c2d0; }
.hw__card li::before { content: '– '; color: var(--accent); }

.hw__rail { position: absolute; z-index: 3; right: clamp(0.75rem, 2vw, 1.5rem); top: 50%; transform: translateY(-50%); margin: 0; padding: 0; list-style: none; display: grid; gap: 10px; }
.hw__rail li { width: 2px; height: 24px; background: rgba(148, 163, 184, 0.35); transition: background 0.3s, height 0.3s; }
.hw__rail li.on { background: var(--accent); height: 40px; }

.swap-enter-active, .swap-leave-active { transition: opacity 0.25s ease, transform 0.25s ease; }
.swap-enter-from { opacity: 0; transform: translateY(8px); }
.swap-leave-to { opacity: 0; transform: translateY(-8px); }

@media (prefers-reduced-motion: reduce) {
  .hw { height: 300vh; }
  .swap-enter-active, .swap-leave-active { transition: none; }
}
</style>