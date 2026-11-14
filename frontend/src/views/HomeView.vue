<script setup>
import HeroEarth from '../components/HeroEarth.vue'
import HardwareAssembly from '@/components/HardwareAssembly.vue' // <-- Naya Hardware Assembly component import kiya
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api } from '@/api/client'
import ProductCard from '@/components/ProductCard.vue'
import LoadError from '@/components/LoadError.vue'
import { useSeo } from '@/composables/useSeo'

const values = [
  { name: 'Fast', body: 'Parallel architectures, deterministic latency, throughput-per-watt that ships.' },
  { name: 'Reliable', body: 'Verification-first design. Heritage you can audit, not heritage you have to take on faith.' },
  { name: 'Robust', body: 'Built for orbits, factory floors, and defense supply chains — not a controlled bench.' },
]

const products = ref([])
const posts = ref([])
const loading = ref(true)
const error = ref(false)

async function load() {
  loading.value = true
  error.value = false
  try {
    const [p, b] = await Promise.all([api.listProducts(), api.listPosts()])
    products.value = p
    posts.value = b.slice(0, 3)
  } catch (e) { error.value = true }
  finally { loading.value = false }
}

onMounted(load)

useSeo(() => ({
  title: 'RisingCompute — Space-grade compute IP cores for AI, satellites & robotics',
  description: 'Space-grade compute IP cores for satellites, defence electronics, and robotics: AI inference, hardware cryptography, and SpaceWire/CAN communication blocks. Flight-proven, designed in India, licensed for your FPGA or ASIC.',
  canonical: '/',
}))
</script>

<template>
  <!-- 1. Hero Earth Section -->
  <HeroEarth />

  <!-- 2. NEW: Scroll-Driven 3D Hardware Assembly Section -->
  <HardwareAssembly />

  <!-- VALUES -->
  <section class="section section--tight">
    <div class="container">
      <div class="values-grid">
        <div v-for="v in values" :key="v.name" class="value">
          <h3>{{ v.name }}.</h3>
          <p>{{ v.body }}</p>
        </div>
      </div>
    </div>
  </section>
  
  <!-- PRODUCTS -->
  <section class="section">
    <div class="container">
      <div class="section-head">
        <span class="eyebrow">What we ship</span>
        <h2>One vendor for AI, security, and comms IP.</h2>
        <p class="muted section-head__lead">
          Our IP catalogue covers the three blocks every modern payload, robot, and edge product
          ends up integrating — usually from three different vendors.
        </p>
      </div>

      <div v-if="loading" class="dim mono">Loading products…</div>
      <LoadError
        v-else-if="error"
        message="We couldn't load the IP catalogue just now."
        @retry="load"
      />
      <div v-else class="grid grid--3">
        <ProductCard v-for="p in products" :key="p.slug" :product="p" />
      </div>
    </div>
  </section>

  <!-- PROOF -->
  <section class="section proof">
    <div class="container proof__inner">
      <div>
        <span class="eyebrow">Flight heritage</span>
        <h2>Our IP has flown.<br/>Yours can too.</h2>
        <p class="muted">
          The founding team spent two years inside the SSPACE lab at IIST building computation
          systems for satellites. The IP that flew on those missions is the same IP we're
          productising for the open market.
        </p>
        <RouterLink to="/about" class="btn btn--ghost">Read our story →</RouterLink>
      </div>
      <div class="proof__stats">
        <div><strong>2+</strong><span>years in flight programmes</span></div>
        <div><strong>3</strong><span>IP cores in customer-ready testing</span></div>
        <div><strong>5</strong><span>engineers across system + RTL</span></div>
      </div>
    </div>
  </section>

  <!-- BLOG -->
  <section class="section">
    <div class="container">
      <div class="section-head">
        <span class="eyebrow">Insights</span>
        <h2>Notes from the lab.</h2>
      </div>

      <div v-if="loading" class="dim mono">Loading…</div>
      <LoadError
        v-else-if="error"
        message="We couldn't load the latest posts just now."
        @retry="load"
      />
      <div v-else class="grid grid--3">
        <RouterLink
          v-for="post in posts"
          :key="post.slug"
          :to="`/blog/${post.slug}`"
          class="post-card"
        >
          <span class="pill">{{ post.category_label }}</span>
          <h3>{{ post.title }}</h3>
          <p class="muted">{{ post.excerpt }}</p>
          <span class="mono dim">{{ post.author_name }} · {{ post.read_time_minutes }} min</span>
        </RouterLink>
      </div>
    </div>
  </section>

  <!-- CTA -->
  <section class="section cta">
    <div class="container cta__inner">
      <h2>Start an evaluation.</h2>
      <p class="muted">One business-day reply. Conversations land with an engineer, not a sales rep.</p>
      <RouterLink to="/contact" class="btn btn--primary">Talk to us</RouterLink>
    </div>
  </section>
</template>

<style scoped>
/* ---------- Hero ---------- */
.hero {
  padding: var(--space-9) 0 var(--space-8);
  position: relative;
  overflow: hidden;
}
.hero__inner {
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  gap: var(--space-7);
  align-items: center;
}
@media (max-width: 980px) {
  .hero__inner { grid-template-columns: 1fr; }
  .hero__visual { order: -1; max-width: 380px; margin: 0 auto; }
}
.hero__sub {
  font-size: 1.15rem;
  line-height: 1.8;
  color: var(--color-text-muted);
  max-width: 560px;
  margin: var(--space-4) 0 var(--space-6);
  letter-spacing: 0.01em;
}

.hero__sub strong {
  color: var(--color-text);
  font-weight: 600;
}
.hero__cta {
  display: flex;
  gap: var(--space-3);
  flex-wrap: wrap;
  margin-bottom: var(--space-6);
  align-items: center;
}

.hero__proof {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}
.hero__visual svg {
  width: 100%;
  height: auto;
  max-width: 480px;
  filter: drop-shadow(0 10px 40px rgba(0, 229, 255, 0.15));
}

/* ---------- Values ---------- */
.values-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-5);
}
@media (max-width: 760px) { .values-grid { grid-template-columns: 1fr; } }
.value {
  border-left: 2px solid var(--color-accent);
  padding: var(--space-2) var(--space-5);
}
.value h3 { font-size: 1.4rem; margin-bottom: var(--space-2); }
.value p { margin: 0; color: var(--color-text-muted); }

/* ---------- Section heads ---------- */
.section-head { margin-bottom: var(--space-6); max-width: 720px; }
.section-head h2 { margin-bottom: var(--space-3); }
.section-head__lead { font-size: 1.05rem; }

/* ---------- Proof ---------- */
.proof {
  background: linear-gradient(180deg, transparent, var(--color-bg-soft), transparent);
  border-top: 1px solid var(--color-border-soft);
  border-bottom: 1px solid var(--color-border-soft);
}
.proof__inner {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: var(--space-7);
  align-items: center;
}
@media (max-width: 860px) { .proof__inner { grid-template-columns: 1fr; } }
.proof__stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-4);
}
.proof__stats > div {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: var(--space-5) var(--space-4);
  text-align: center;
}
.proof__stats strong {
  display: block;
  font-size: 2rem;
  color: var(--color-accent);
  font-family: var(--font-mono);
  margin-bottom: var(--space-1);
}
.proof__stats span { color: var(--color-text-dim); font-size: 0.85rem; }

/* ---------- Blog tease ---------- */
.post-card {
  background: linear-gradient(180deg, var(--color-surface), var(--color-surface-2));
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--space-5);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  color: var(--color-text);
  transition: border-color var(--transition), transform var(--transition);
}
.post-card:hover {
  border-color: rgba(0, 229, 255, 0.4);
  transform: translateY(-3px);
  color: var(--color-text);
}
.post-card h3 { margin: 0; font-size: 1.2rem; }
.post-card p { margin: 0; flex: 1; }

/* ---------- Final CTA ---------- */
.cta {
  text-align: center;
  background:
    radial-gradient(600px 240px at 50% 50%, rgba(0, 229, 255, 0.12), transparent 70%);
}
.cta__inner { max-width: 640px; margin: 0 auto; }
.cta h2 { margin-bottom: var(--space-3); }
.cta p { margin-bottom: var(--space-5); }

/* ================================================================
   SPACE THEME ADDITIONS
   ================================================================ */

/* grid + fade behind every section, content stays above it */
.section { position: relative; isolation: isolate; }
.section > .container { position: relative; z-index: 1; }

.section::before {
  content: '';
  position: absolute; inset: 0; z-index: 0; pointer-events: none;
  background-image:
    linear-gradient(rgba(0, 229, 255, 0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 229, 255, 0.045) 1px, transparent 1px);
  background-size: 48px 48px;
  -webkit-mask-image: radial-gradient(ellipse 80% 70% at 50% 40%, #000 30%, transparent 100%);
  mask-image: radial-gradient(ellipse 80% 70% at 50% 40%, #000 30%, transparent 100%);
}

/* hairline at the top of each section, brightest in the middle */
.section::after {
  content: '';
  position: absolute; top: 0; left: 10%; right: 10%; height: 1px;
  pointer-events: none;
  background: linear-gradient(90deg, transparent, rgba(0, 229, 255, 0.45), transparent);
}

/* eyebrow gets a short rule in front, like a coordinate tick */
.eyebrow { display: inline-flex; align-items: center; gap: 0.6rem; }
.eyebrow::before {
  content: '';
  width: 18px; height: 1px;
  background: var(--color-accent, #00e5ff);
}

/* values: faint accent wash and a crosshair on the corner */
.value {
  position: relative;
  background: linear-gradient(90deg, rgba(0, 229, 255, 0.06), transparent 70%);
}
.value::before {
  content: '+';
  position: absolute; top: -0.7rem; left: -0.5rem;
  font-family: var(--font-mono, ui-monospace, Menlo, monospace);
  font-size: 0.9rem; line-height: 1;
  color: var(--color-accent, #00e5ff);
}

/* proof stats: glass panels with corner brackets */
.proof__stats > div {
  position: relative;
  background: rgba(8, 14, 28, 0.6);
  backdrop-filter: blur(6px);
  border-color: rgba(0, 229, 255, 0.18);
}
.proof__stats > div::before,
.proof__stats > div::after {
  content: '';
  position: absolute; width: 10px; height: 10px;
  border: 0 solid var(--color-accent, #00e5ff);
}
.proof__stats > div::before { top: -1px; left: -1px; border-top-width: 1px; border-left-width: 1px; }
.proof__stats > div::after { bottom: -1px; right: -1px; border-bottom-width: 1px; border-right-width: 1px; }

/* blog cards: top glow line, lit edge on hover */
.post-card {
  position: relative; overflow: hidden;
  background: linear-gradient(180deg, rgba(10, 18, 34, 0.9), rgba(5, 10, 22, 0.9));
  border-color: rgba(0, 229, 255, 0.14);
}
.post-card::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 1px;
  background: linear-gradient(90deg, transparent, rgba(0, 229, 255, 0.5), transparent);
  opacity: 0.5;
  transition: opacity var(--transition, 0.2s ease);
}
.post-card:hover::before { opacity: 1; }
.post-card:hover {
  box-shadow: 0 0 0 1px rgba(0, 229, 255, 0.25), 0 12px 40px -12px rgba(0, 229, 255, 0.25);
}

/* final CTA: framed like a control panel */
.cta__inner {
  padding: var(--space-6, 2.5rem) var(--space-5, 1.5rem);
  border: 1px solid rgba(0, 229, 255, 0.2);
  border-radius: 4px;
  background: rgba(5, 10, 22, 0.55);
  backdrop-filter: blur(6px);
}
</style>