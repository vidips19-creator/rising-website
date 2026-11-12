<template>
  <section ref="journey" class="journey" :class="{ nogl }">
    <div class="stage">
      <canvas ref="canvas" aria-hidden="true"></canvas>
      <div
        v-for="(l, i) in labels"
        :key="l"
        class="tag"
        :class="{ l: i === 0 }"
        :ref="(el) => (tags[i] = el)"
      >
        <i></i>
        <span>{{ l }}</span>
      </div>
      <p class="credit">
        Earth imagery: NASA/GSFC/Reto Stöckli · Satellite model: NASA/Christopher R. Meaney
      </p>
      <p class="debug">{{ status }}</p>
    </div>

    <div class="beats">
      <div class="beat">
        <div>
          <h1>Accelerating the compute.</h1>
          <p>Space-grade IP cores for AI, satellites and robotics. Designed in India, flown in orbit.</p>
          <div class="row">
            <RouterLink class="btn" to="/contact" @mouseenter="playClickSound">Start an evaluation</RouterLink>
            <RouterLink class="btn ghost" to="/products" @mouseenter="playClickSound">Explore the IP cores</RouterLink>
          </div>
        </div>
      </div>
      <div class="beat">
        <div>
          <h2>Three cores. One satellite.</h2>
          <p>AI inference, cryptography and communication blocks: the same kind of IP that has flown in orbit.</p>
        </div>
      </div>
      <div class="beat">
        <div>
          <h2>Flight-proven. Now licensable.</h2>
          <p>Built in the SSPACE lab at IIST, ready to drop into your FPGA or ASIC design.</p>
          <div class="row">
            <RouterLink class="btn" to="/products" @mouseenter="playClickSound">See the catalogue</RouterLink>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, onBeforeUnmount, ref } from 'vue'
import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'

// Files live in frontend/public/
const TEX_DAY = '/textures/earth-day.jpg'
const TEX_NIGHT = '/textures/earth-night.png'
const MODEL = '/models/satellite.glb'
const SAT_SIZE = 0.55
const ORBIT_R = 1.5
const TILT = 0.45
const SAT_ROTATION = [0, 0, 0]

const labels = ['AI inference', 'Cybersecurity', 'Communication (SpaceWire, CAN)']
const journey = ref(null)
const canvas = ref(null)
const nogl = ref(false)
const status = ref('textures: loading...')
const tags = []
let stop = () => {}

// --- Procedural Sci-Fi Audio Synthesizer ---
let audioCtx = null

const initAudio = () => {
  if (audioCtx) return
  audioCtx = new (window.AudioContext || window.webkitAudioContext)()
}

const playClickSound = () => {
  try {
    initAudio()
    if (!audioCtx) return
    
    const osc = audioCtx.createOscillator()
    const gain = audioCtx.createGain()
    
    osc.type = 'sine'
    osc.frequency.setValueAtTime(800, audioCtx.currentTime)
    osc.frequency.exponentialRampToValueAtTime(200, audioCtx.currentTime + 0.05)
    
    gain.gain.setValueAtTime(0.05, audioCtx.currentTime)
    gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.05)
    
    osc.connect(gain)
    gain.connect(audioCtx.destination)
    
    osc.start()
    osc.stop(audioCtx.currentTime + 0.05)
  } catch (e) {
    // Autoplay handled
  }
}

onMounted(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
  let R
  try {
    R = new THREE.WebGLRenderer({ canvas: canvas.value, antialias: true, powerPreference: 'high-performance' })
  } catch (e) {
    nogl.value = true
    return
  }
  const S = new THREE.Scene()
  S.background = new THREE.Color(0x030712)
  const cam = new THREE.PerspectiveCamera(40, 1, 0.05, 300)
  const piv = new THREE.Group()
  S.add(piv)

  const SUN = new THREE.Vector3(5, 2, 4).normalize()
  S.add(new THREE.AmbientLight(0x8fa3d8, 0.6))
  const sunLight = new THREE.DirectionalLight(0xfff2dd, 2.0)
  sunLight.position.copy(SUN).multiplyScalar(10)
  S.add(sunLight)

  // Earth
  const globe = new THREE.Mesh(
    new THREE.SphereGeometry(1, 128, 64),
    new THREE.MeshBasicMaterial({ color: 0x0e2a5c })
  )
  piv.add(globe)

  const tl = new THREE.TextureLoader()
  tl.loadAsync(TEX_DAY)
    .then((d) => {
      status.value = 'textures: OK'
      d.colorSpace = THREE.SRGBColorSpace
      d.anisotropy = R.capabilities.getMaxAnisotropy()
      
      // Clean standard material so it never turns black in the middle
      globe.material = new THREE.MeshStandardMaterial({
        map: d,
        roughness: 0.7,
        metalness: 0.1,
      })
    })
    .catch((e) => {
      status.value = 'TEXTURE ERROR: ' + (e && e.message ? e.message : e)
      console.error('HeroEarth textures:', e)
    })

  // Cinematic Atmosphere Rim Glow
  const atm = new THREE.Mesh(
    new THREE.SphereGeometry(1.18, 64, 48),
    new THREE.ShaderMaterial({
      transparent: true,
      side: THREE.BackSide,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      vertexShader: `varying vec3 n;void main(){n=normalize(normalMatrix*normal);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `varying vec3 n;void main(){
        float i=pow(clamp(-n.z*1.8,0.,1.),2.2)*0.75;
        gl_FragColor=vec4(0.18,0.52,1.0,1.0)*i;}`,
    })
  )
  piv.add(atm)

  // Multi-layered Starfield
  const sp = new Float32Array(6000)
  for (let i = 0; i < 2000; i++) {
    const u = Math.random() * 6.283, w = Math.acos(2 * Math.random() - 1)
    sp[i * 3] = 120 * Math.sin(w) * Math.cos(u)
    sp[i * 3 + 1] = 120 * Math.cos(w)
    sp[i * 3 + 2] = 120 * Math.sin(w) * Math.sin(u)
  }
  const sg = new THREE.BufferGeometry()
  sg.setAttribute('position', new THREE.BufferAttribute(sp, 3))
  S.add(new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xffffff, size: 0.25, transparent: true, opacity: 0.8 })))

  // Orbit Line
  const orb = (a) =>
    new THREE.Vector3(
      Math.cos(a) * ORBIT_R,
      Math.sin(a) * ORBIT_R * Math.sin(TILT),
      Math.sin(a) * ORBIT_R * Math.cos(TILT)
    )
  const pts = []
  for (let i = 0; i <= 128; i++) pts.push(orb((i / 128) * Math.PI * 2))
  piv.add(
    new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(pts),
      new THREE.LineBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.35 })
    )
  )

  // Satellite
  const sat = new THREE.Group()
  piv.add(sat)
  const holder = new THREE.Group()
  holder.rotation.set(...SAT_ROTATION)
  sat.add(holder)
  const fallback = () => {
    const mb = new THREE.MeshStandardMaterial({ color: 0x9aa4c4, metalness: 0.7, roughness: 0.4 })
    const mp = new THREE.MeshStandardMaterial({ color: 0x1b2a6b, metalness: 0.5, roughness: 0.35 })
    const add = (g, m, x) => { const o = new THREE.Mesh(g, m); o.position.x = x; holder.add(o) }
    add(new THREE.BoxGeometry(0.22, 0.15, 0.15), mb, 0)
    add(new THREE.BoxGeometry(0.34, 0.006, 0.14), mp, -0.3)
    add(new THREE.BoxGeometry(0.34, 0.006, 0.14), mp, 0.3)
  }
  new GLTFLoader()
    .loadAsync(MODEL)
    .then((g) => {
      const m = g.scene
      const box = new THREE.Box3().setFromObject(m)
      const size = box.getSize(new THREE.Vector3())
      const k = SAT_SIZE / Math.max(size.x, size.y, size.z)
      m.scale.setScalar(k)
      m.position.sub(box.getCenter(new THREE.Vector3()).multiplyScalar(k))
      holder.add(m)
    })
    .catch(() => {
      console.warn('HeroEarth: satellite.glb not found, using fallback')
      fallback()
    })

  // Anchors
  const anchors = []
  const mats = []
  ;[[-0.14, 0.1, -0.1], [0.14, 0.1, -0.1], [0, -0.12, -0.1]].forEach((p) => {
    const mat = new THREE.MeshBasicMaterial({ color: 0x22d3ee })
    const o = new THREE.Mesh(new THREE.SphereGeometry(0.014, 16, 16), mat)
    o.position.set(...p)
    sat.add(o)
    anchors.push(o)
    mats.push(mat)
  })

  // Mouse Parallax Setup
  let mouseX = 0, mouseY = 0, targetX = 0, targetY = 0
  const onMouseMove = (e) => {
    targetX = (e.clientX / innerWidth - 0.5) * 0.3
    targetY = (e.clientY / innerHeight - 0.5) * 0.3
  }
  addEventListener('mousemove', onMouseMove, { passive: true })

  // Scroll & Resize
  let prog = 0, sm = 0, visible = true
  const onScroll = () => {
    const b = journey.value.getBoundingClientRect()
    prog = Math.min(1, Math.max(0, -b.top / (journey.value.offsetHeight - innerHeight)))
    visible = b.bottom > 0 && b.top < innerHeight
  }
  const resize = () => {
    R.setPixelRatio(Math.min(devicePixelRatio, 2))
    R.setSize(innerWidth, innerHeight, false)
    cam.aspect = innerWidth / innerHeight
    cam.updateProjectionMatrix()
    piv.position.x = innerWidth > 820 ? 0.95 : 0
    onScroll()
  }
  addEventListener('resize', resize)
  addEventListener('scroll', onScroll, { passive: true })
  resize()

  const ss = (a, b, x) => {
    const t = Math.min(1, Math.max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)
  }
  const up = new THREE.Vector3(0, 1, 0)
  const ep = new THREE.Vector3(), sw = new THREE.Vector3(), v = new THREE.Vector3()
  const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3()

  let raf = 0
  const frame = (t) => {
    raf = requestAnimationFrame(frame)
    if (!visible) return

    mouseX += (targetX - mouseX) * 0.05
    mouseY += (targetY - mouseY) * 0.05
    piv.rotation.y = mouseX + (reduce ? 0 : t * 0.00003)
    piv.rotation.x = mouseY

    sm = reduce ? prog : sm + (prog - sm) * 0.08
    globe.rotation.y = 0.5 + sm * 1.4
    sat.position.copy(orb(0.9 + sm * 5.2))
    piv.updateMatrixWorld(true)
    sat.lookAt(piv.position)
    piv.getWorldPosition(ep)
    sat.getWorldPosition(sw)

    A.set(0, 0.25, innerWidth > 820 ? 4.4 : 5.6)
    const out = sw.clone().sub(ep).normalize()
    const tg = new THREE.Vector3().crossVectors(up, out).normalize()
    B.copy(sw).addScaledVector(out, 0.85).addScaledVector(up, 0.22).addScaledVector(tg, 0.5)
    C.set(ep.x - 1.5, 0.5, 2.7)
    const w1 = ss(0.1, 0.42, sm), w2 = ss(0.72, 0.95, sm)
    const wa = 1 - w1, wb = w1 * (1 - w2), wc = w1 * w2
    
    cam.position.set(
      A.x * wa + B.x * wb + C.x * wc,
      A.y * wa + B.y * wb + C.y * wc,
      A.z * wa + B.z * wb + C.z * wc
    )
    cam.lookAt(
      ep.x * wa + sw.x * wb + (ep.x + 0.25) * wc,
      ep.y * wa + sw.y * wb,
      ep.z * (wa + wc) + sw.z * wb
    )

    const op = ss(0.3, 0.46, sm) * (1 - ss(0.62, 0.74, sm))
    anchors.forEach((a, i) => {
      a.scale.setScalar(reduce ? 1 : 1.2 + Math.sin(t * 0.005 + i * 2) * 0.4)
      a.getWorldPosition(v)
      v.project(cam)
      const el = tags[i]
      if (el) {
        el.style.transform = `translate(${(v.x * 0.5 + 0.5) * innerWidth}px,${(-v.y * 0.5 + 0.5) * innerHeight}px)`
        el.style.opacity = op
      }
    })
    R.render(S, cam)
  }
  raf = requestAnimationFrame(frame)

  stop = () => {
    cancelAnimationFrame(raf)
    removeEventListener('resize', resize)
    removeEventListener('scroll', onScroll)
    removeEventListener('mousemove', onMouseMove)
    R.dispose()
  }
})

onBeforeUnmount(() => stop())
</script>

<style scoped>
.journey { position: relative; height: 400vh; background: #030712; color: #e8ecf4; }
.journey.nogl { background: radial-gradient(circle at 70% 40%, #1b2a6b, #030712 70%); }
.stage { position: sticky; top: 0; height: 100vh; overflow: hidden; }
canvas { display: block; width: 100%; height: 100%; }
.beats { position: absolute; top: 0; left: 0; right: 0; z-index: 2; pointer-events: none; }
.beat { min-height: 100vh; display: flex; align-items: center; padding: 96px 24px; }
.beat > div { max-width: 520px; }
.debug { position: absolute; left: 16px; bottom: 12px; z-index: 3; margin: 0; font-size: 12px; color: #22d3ee; }
.beat h1 { font-size: clamp(40px, 5vw, 72px); font-weight: 800; line-height: 1.02; letter-spacing: -0.02em; margin: 0; color: #fff; }
.beat h2 { font-size: clamp(34px, 4.6vw, 58px); font-weight: 800; line-height: 1.05; letter-spacing: -0.02em; margin: 0; color: #fff; }
.beat p { font-size: 19px; line-height: 1.5; color: #b9c2e3; margin: 20px 0 0; }
.row { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 28px; pointer-events: auto; }
.btn { display: inline-block; background: #22d3ee; color: #0b1437; font-weight: 600; padding: 13px 22px; border-radius: 8px; text-decoration: none; transition: transform 0.2s ease, box-shadow 0.2s ease; }
.btn:hover { transform: translateY(-2px); box-shadow: 0 0 20px rgba(34, 211, 238, 0.4); }
.btn.ghost { background: none; color: #fff; border: 1px solid #3a4a8a; }
.tag { position: absolute; left: 0; top: 0; z-index: 1; display: flex; align-items: center; opacity: 0; pointer-events: none; font-size: 14px; font-weight: 600; white-space: nowrap; will-change: transform; transition: opacity 0.3s ease; }
.tag i { width: 10px; height: 10px; margin: -5px; border: 2px solid #22d3ee; border-radius: 50%; flex: none; box-shadow: 0 0 8px #22d3ee; }
.tag span { position: relative; margin-left: 30px; padding: 6px 12px; background: rgba(5, 10, 31, 0.85); backdrop-filter: blur(8px); border: 1px solid rgba(34, 211, 238, 0.4); border-radius: 6px; box-shadow: 0 4px 20px rgba(0,0,0,0.5); }
.tag span::before { content: ''; position: absolute; left: -26px; top: 50%; width: 26px; height: 1px; background: #22d3ee; }
.tag.l { flex-direction: row-reverse; }
.tag.l span { margin: 0 30px 0 0; }
.tag.l span::before { left: auto; right: -26px; }
.credit { position: absolute; right: 16px; bottom: 12px; margin: 0; font-size: 11px; color: #6b7280; }
@media (max-width: 820px) {
  .beat { align-items: flex-end; padding-bottom: 64px; }
  .tag { font-size: 12px; }
}
</style>