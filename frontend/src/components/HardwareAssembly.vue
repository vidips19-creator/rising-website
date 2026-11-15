<script setup>
import { onMounted, onBeforeUnmount, ref, computed } from 'vue'
import { RouterLink } from 'vue-router'
import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

const wrap = ref(null)
const canvasHost = ref(null)
const progress = ref(0)
const temp = ref(34.2)
const activeIndex = ref(0)
const callouts = ref([])
const showCallouts = ref(true)
const hoverKey = ref(null)
const pinnedKey = ref(null)

// NOTE: placeholder copy. Replace the specs with your real numbers.
const partInfo = {
  shield: {
    kind: 'Radiation shield', name: 'Rad-tol shielding',
    desc: 'Graded laminate plate that cuts the radiation dose reaching the electronics underneath.',
    specs: { Material: 'Ta/Al laminate', Thickness: '2.0 mm', Role: 'Dose attenuation' },
  },
  heat: {
    kind: 'Thermal', name: 'Heatsink and gap pad',
    desc: 'Machined fins pull heat out of the FPGA lid through a compliant thermal pad.',
    specs: { Material: 'Machined aluminum', Fins: '12', Interface: 'Gap pad on FPGA lid' },
  },
  fpga: {
    kind: 'Compute', name: 'Space-grade compute core',
    desc: 'The radiation-tolerant FPGA that hosts our AI inference, cryptography and SpaceWire/CAN IP cores.',
    specs: { Hosts: 'AI, crypto, SpaceWire/CAN', Package: 'Ceramic, nickel lid', Status: 'Active' },
  },
  power: {
    kind: 'Power', name: 'Power management',
    desc: 'Regulators, inductors and tantalum capacitors that keep the rails clean for the compute core.',
    specs: { Rails: '3V3 / 1V0', Regulators: '3', Storage: 'Tantalum caps' },
  },
  board: {
    kind: 'Base board', name: 'Flight PCB',
    desc: 'Multilayer base board carrying the SMD passives, status LEDs and the J1 header.',
    specs: { Header: 'J1, 2 x 20 pin', Passives: 'SMD 0402 class', Revision: 'RC-FLT-01 Rev B' },
  },
}
const shownKey = computed(() => hoverKey.value || pinnedKey.value)
const activePart = computed(() => (shownKey.value ? partInfo[shownKey.value] : null))
const isPinnedShown = computed(() => !!shownKey.value && shownKey.value === pinnedKey.value)
const raycaster = new THREE.Raycaster()
const ptr = new THREE.Vector2()
let hoverBox = null

const calloutDefs = [
  { key: 'shield', side: 'right', name: 'Rad-Tol Shielding', spec: 'Ta/Al laminate, 2.0 mm', from: 0.38, to: 0.55 },
  { key: 'heat', side: 'right', name: 'Thermal Dissipation', spec: 'Machined aluminum fins', from: 0.38, to: 0.55 },
  { key: 'fpga', side: 'right', name: 'Compute Core', spec: 'Rad-hard FPGA', from: 0.72, to: 0.88 },
  { key: 'power', side: 'left', name: 'Power Management', spec: '3V3 / 1V0 regulators', from: 0.72, to: 0.88 },
]
const anchors = {}
const _v = new THREE.Vector3()
let io = null, running = false, isMobile = false, reduceMotion = false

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
  isMobile = window.matchMedia('(max-width: 860px)').matches
  reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const w = canvasHost.value.clientWidth
  const h = canvasHost.value.clientHeight

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, isMobile ? 1.5 : 2))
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
  key.shadow.mapSize.set(isMobile ? 1024 : 2048, isMobile ? 1024 : 2048)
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
  const N = isMobile ? 60 : 130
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

  const mk = (parent, x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); parent.add(o); return o }
  anchors.shield = mk(shield, 1.7, 1.1, 0.4)
  anchors.heat = mk(heat, 0.8, 0.92, 0.5)
  anchors.fpga = mk(fpga, 0.55, 0.152, 0.55)
  anchors.power = mk(power, -1.85, 0.11, 1.0)

  board.userData.part = 'board'
  fpga.userData.part = 'fpga'
  power.userData.part = 'power'
  heat.userData.part = 'heat'
  shield.userData.part = 'shield'
  hoverBox = new THREE.Box3Helper(new THREE.Box3(), 0x00e5ff)
  hoverBox.material.depthTest = false
  hoverBox.material.transparent = true
  hoverBox.renderOrder = 10
  hoverBox.visible = false
  scene.add(hoverBox)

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

  root.rotation.y = -0.5 + p * 0.8 + (reduceMotion ? 0 : Math.sin(t * 0.4) * 0.03)

  const fit = clamp(1.25 / camera.aspect, 1, 2.2)
  const dist = (0.78 + lift * 0.22) * fit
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

function pick(e) {
  const rect = renderer.domElement.getBoundingClientRect()
  ptr.set(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1)
  raycaster.setFromCamera(ptr, camera)
  const hits = raycaster.intersectObjects(parts.root.children, true)
  for (const h of hits) {
    let o = h.object
    while (o && !o.userData.part) o = o.parent
    if (o) return o.userData.part
  }
  return null
}

function onMove(e) {
  const k = pick(e)
  if (k !== hoverKey.value) hoverKey.value = k
  renderer.domElement.style.cursor = k ? 'pointer' : ''
}

function onLeave() {
  hoverKey.value = null
  renderer.domElement.style.cursor = ''
}

function onClick(e) {
  const k = pick(e)
  pinnedKey.value = k && k !== pinnedKey.value ? k : null
}

function updateCallouts() {
  const W = canvasHost.value.clientWidth
  const H = canvasHost.value.clientHeight
  showCallouts.value = W >= 640
  if (!showCallouts.value) return
  const p = progress.value
  const items = calloutDefs.map((d) => {
    anchors[d.key].getWorldPosition(_v)
    _v.project(camera)
    const ax = (_v.x * 0.5 + 0.5) * W
    const ay = (-_v.y * 0.5 + 0.5) * H
    const right = d.side === 'right'
    return {
      d, ax, ay, right,
      ex: right ? Math.min(ax + 30, W - 174) : Math.max(ax - 30, 174),
      ey: clamp(ay - 30, 30, H - 40),
      edge: right ? W - 4 : 4,
      opacity: ease(seg(p, d.from, d.to)),
    }
  })
  ;[true, false].forEach((side) => {
    const g = items.filter((i) => i.right === side).sort((a, b) => a.ey - b.ey)
    for (let i = 1; i < g.length; i++) if (g[i].ey - g[i - 1].ey < 56) g[i].ey = g[i - 1].ey + 56
  })
  if (items.every((i) => i.opacity === 0) && callouts.value.every((c) => c.opacity === 0)) return
  callouts.value = items.map((i) => ({
    key: i.d.key, name: i.d.name, spec: i.d.spec, opacity: i.opacity, right: i.right,
    ax: i.ax, ay: i.ay, ey: i.ey, edge: i.edge,
    points: `${i.ax},${i.ay} ${i.ex},${i.ey} ${i.edge},${i.ey}`,
  }))
}

function loop() {
  if (!running) return
  update(progress.value)
  const hk = shownKey.value
  hoverBox.visible = !!hk
  if (hk) hoverBox.box.setFromObject(parts[hk])
  renderer.render(scene, camera)
  updateCallouts()
  raf = requestAnimationFrame(loop)
}

function start() {
  if (running) return
  running = true
  loop()
}

function stop() {
  running = false
  cancelAnimationFrame(raf)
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
  const el = renderer.domElement
  el.addEventListener('pointermove', onMove)
  el.addEventListener('pointerleave', onLeave)
  el.addEventListener('click', onClick)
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
        <p class="hw__hint">Hover or tap a part on the board for details.</p>
      </div>

      <div class="hw__stage">
        <div ref="canvasHost" class="hw__canvas"></div>
        <svg v-if="showCallouts" class="hw__callouts" aria-hidden="true">
          <g v-for="c in callouts" :key="c.key" :opacity="c.opacity">
            <circle :cx="c.ax" :cy="c.ay" r="9" class="halo" />
            <circle :cx="c.ax" :cy="c.ay" r="3.5" class="dot" />
            <polyline :points="c.points" class="line" />
            <text :x="c.edge" :y="c.ey - 20" :text-anchor="c.right ? 'end' : 'start'" class="t1">{{ c.name }}</text>
            <text :x="c.edge" :y="c.ey - 6" :text-anchor="c.right ? 'end' : 'start'" class="t2">{{ c.spec }}</text>
          </g>
        </svg>

        <aside v-if="activePart" class="hw__card">
          <button v-if="isPinnedShown" class="hw__card-x" aria-label="Close" @click="pinnedKey = null">×</button>
          <p class="hw__card-kind">{{ activePart.kind }}</p>
          <h3>{{ activePart.name }}</h3>
          <p class="hw__card-desc">{{ activePart.desc }}</p>
          <dl>
            <div v-for="(val, key) in activePart.specs" :key="key"><dt>{{ key }}</dt><dd>{{ val }}</dd></div>
          </dl>
          <RouterLink v-if="isPinnedShown" to="/contact" class="hw__card-link">Discuss this block →</RouterLink>
          <p v-else class="hw__card-hint">Click the part to pin this card</p>
        </aside>
      </div>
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
.hw__stage { position: relative; width: 100%; height: 100%; min-height: 360px; }
.hw__canvas { position: absolute; inset: 0; z-index: 1; }
.hw__canvas :deep(canvas) { display: block; touch-action: pan-y; }
.hw__hint { margin: 1.5rem 0 0; font-size: 0.8rem; color: #64748b; }
.hw__card {
  position: absolute; top: 12px; left: 12px; z-index: 3; width: 270px;
  padding: 14px 16px; color: #e6edf7;
  background: rgba(8, 14, 28, 0.82); backdrop-filter: blur(10px);
  border: 1px solid rgba(0, 229, 255, 0.35); border-radius: 6px;
}
.hw__card-kind { margin: 0 0 4px; font-size: 0.72rem; color: #00e5ff; }
.hw__card h3 { margin: 0 0 6px; font-size: 1.05rem; }
.hw__card-desc { margin: 0 0 10px; font-size: 0.82rem; line-height: 1.5; color: #94a3b8; }
.hw__card dl { margin: 0 0 10px; display: grid; gap: 4px; }
.hw__card dl div { display: flex; justify-content: space-between; gap: 12px; font-size: 0.78rem; border-top: 1px solid rgba(148, 163, 184, 0.15); padding-top: 4px; }
.hw__card dt { color: #64748b; }
.hw__card dd { margin: 0; font-family: ui-monospace, Menlo, monospace; text-align: right; }
.hw__card-link { font-size: 0.82rem; color: #00e5ff; }
.hw__card-hint { margin: 0; font-size: 0.72rem; color: #64748b; }
.hw__card-x { position: absolute; top: 6px; right: 8px; background: none; border: 0; color: #94a3b8; font-size: 1.2rem; cursor: pointer; line-height: 1; }
.hw__callouts { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 2; pointer-events: none; overflow: visible; }
.hw__callouts .line { fill: none; stroke: #00e5ff; stroke-width: 1; stroke-opacity: 0.8; }
.hw__callouts .dot { fill: #00e5ff; }
.hw__callouts .halo { fill: none; stroke: #00e5ff; stroke-opacity: 0.35; }
.hw__callouts .t1 { fill: #e6edf7; font: 600 12px ui-monospace, Menlo, monospace; }
.hw__callouts .t2 { fill: #64748b; font: 11px ui-monospace, Menlo, monospace; }

@media (max-width: 860px) {
  .hw__sticky { grid-template-columns: 1fr; grid-template-rows: auto 1fr; align-items: start; gap: 0.5rem; padding-top: 4.5rem; }
  .hw__text h2 { font-size: 1.5rem; margin-bottom: 0.5rem; }
  .hw__body { font-size: 0.9rem; line-height: 1.5; margin-bottom: 1rem; }
  .hw__hud { grid-template-columns: repeat(4, auto); gap: 0.5rem 0.75rem; max-width: none; }
  .hw__hud dd { font-size: 0.72rem; }
  .hw__stage { min-height: 320px; }
  .hw__hint { margin-top: 0.75rem; }
  .hw__card { top: auto; bottom: 8px; left: 8px; right: 8px; width: auto; }
}
@media (prefers-reduced-motion: reduce) {
  .hw { height: 250vh; }
}
</style>