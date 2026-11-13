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
        aria-hidden="true"
      >
        <i></i>
        <span>{{ l }}</span>
      </div>
      <p class="credit">
        Earth imagery: NASA/GSFC/Reto Stöckli. Satellite model: NASA/Christopher R. Meaney.
      </p>
    </div>

    <div class="beats">
      <div class="beat">
        <div class="container">
          <div class="copy">
            <h1>Accelerating the compute.</h1>
            <p>Space-grade IP cores for AI, satellites and robotics. Designed in India, flown in orbit.</p>
            <div class="row">
              <RouterLink class="btn btn--primary" to="/contact">Start an evaluation</RouterLink>
              <RouterLink class="btn btn--ghost" to="/products">Explore the IP cores</RouterLink>
            </div>
          </div>
        </div>
      </div>
      <div class="beat">
        <div class="container">
          <div class="copy">
            <h2>Three cores. One satellite.</h2>
            <p>AI inference, cryptography and communication blocks: the same kind of IP that has flown in orbit.</p>
          </div>
        </div>
      </div>
      <div class="beat">
        <div class="container">
          <div class="copy">
            <h2>Flight-proven. Now licensable.</h2>
            <p>Built in the SSPACE lab at IIST, ready to drop into your FPGA or ASIC design.</p>
            <div class="row">
              <RouterLink class="btn btn--primary" to="/products">See the catalogue</RouterLink>
            </div>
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
const tags = []
let stop = () => {}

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

  // Anchors: invisible points on the satellite that the HTML labels track.
  // The label draws its own marker, so nothing is rendered in the scene.
  const anchors = []
  ;[[-0.14, 0.1, -0.1], [0.14, 0.1, -0.1], [0, -0.12, -0.1]].forEach((p) => {
    const o = new THREE.Object3D()
    o.position.set(...p)
    sat.add(o)
    anchors.push(o)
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

    // Keep the close-up clear of the copy: slide the picture right on wide
    // screens and up on narrow ones, only while the camera is on the satellite.
    const wide = innerWidth > 820
    cam.setViewOffset(
      innerWidth, innerHeight,
      wide ? -0.17 * wb * innerWidth : 0,
      wide ? 0 : 0.16 * wb * innerHeight,
      innerWidth, innerHeight
    )

    const op = ss(0.3, 0.46, sm) * (1 - ss(0.62, 0.74, sm))
    anchors.forEach((a, i) => {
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
/* Three beats, one screen each. Scroll progress 0 / 0.5 / 1 lines up with the
   camera's wide shot, satellite close-up (labels on), and pull-back. */
.journey { position: relative; height: 300vh; background: var(--color-space); }
.journey.nogl { background: radial-gradient(circle at 70% 40%, #1b2a6b, var(--color-space) 70%); }
.journey.nogl canvas { display: none; }
/* Hand the dark scene back to the indigo page at the very end. */
.journey::after {
  content: '';
  position: absolute;
  left: 0; right: 0; bottom: 0;
  height: 24vh;
  z-index: 3;
  background: linear-gradient(180deg, transparent, var(--color-bg));
  pointer-events: none;
}
.stage { position: sticky; top: 0; height: 100vh; overflow: hidden; }
canvas { display: block; width: 100%; height: 100%; }

.beats { position: absolute; inset: 0 0 auto 0; z-index: 4; pointer-events: none; }
.beat { height: 100vh; display: flex; align-items: center; padding: var(--nav-height) 0 var(--space-8); }
.copy { max-width: 520px; }
.copy h1 { font-size: clamp(var(--text-3xl), 5vw, var(--text-5xl)); line-height: 1.05; margin: 0; }
.copy h2 { font-size: clamp(var(--text-2xl), 4.4vw, var(--text-4xl)); line-height: 1.1; margin: 0; }
.copy p { font-size: var(--text-lg); line-height: 1.5; color: var(--color-text-muted); margin: var(--space-5) 0 0; max-width: 34ch; }
.row { display: flex; flex-wrap: wrap; gap: var(--space-3); margin-top: var(--space-6); pointer-events: auto; }
.row .btn--ghost { background: var(--color-space); }

.tag { position: absolute; left: 0; top: 0; z-index: 1; display: flex; align-items: center; opacity: 0; pointer-events: none; font-size: var(--text-sm); font-weight: var(--weight-medium); white-space: nowrap; will-change: transform; }
.tag i { width: 8px; height: 8px; margin: -4px; background: var(--color-accent); border-radius: 50%; flex: none; }
.tag span { position: relative; margin-left: 36px; padding: var(--space-2) var(--space-3); background: var(--color-space); border: 1px solid var(--color-border); border-radius: var(--radius-sm); color: var(--color-text); }
.tag span::before { content: ''; position: absolute; left: -32px; top: 50%; width: 32px; height: 1px; background: var(--color-accent); }
.tag.l { flex-direction: row-reverse; }
.tag.l span { margin: 0 36px 0 0; }
.tag.l span::before { left: auto; right: -32px; }

.credit { position: absolute; right: var(--space-4); bottom: var(--space-3); margin: 0; max-width: none; font-size: var(--text-meta); color: var(--color-text-dim); }

@media (max-width: 820px) {
  .beat { align-items: flex-end; padding-bottom: var(--space-9); }
  .copy p { font-size: var(--text-md); }
  /* Copy sits over the planet on narrow screens; give it a floor to read on. */
  .stage::after {
    content: '';
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 60%;
    background: linear-gradient(180deg, transparent, rgba(3, 7, 18, 0.88) 55%);
    pointer-events: none;
  }
  /* Copy owns the bottom of the screen here, so the credit moves up under the nav. */
  .credit { left: var(--space-5); right: var(--space-5); bottom: auto; top: calc(var(--nav-height) + var(--space-2)); z-index: 1; }
}
</style>
