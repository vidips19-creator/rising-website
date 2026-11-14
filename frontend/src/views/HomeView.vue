<script setup>
import HeroEarth from '../components/HeroEarth.vue'
import HardwareAssembly from '@/components/HardwareAssembly.vue'
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api } from '@/api/client'
import ProductCard from '@/components/ProductCard.vue'
import PostRow from '@/components/PostRow.vue'
import CtaBand from '@/components/CtaBand.vue'
import LoadError from '@/components/LoadError.vue'
import { useSeo } from '@/composables/useSeo'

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

const heritage = [
  { figure: '2+', label: 'years in flight programmes' },
  { figure: '3', label: 'IP cores in customer-ready testing' },
  { figure: '5', label: 'engineers across system and RTL' },
]

const values = [
  { name: 'Fast', body: 'Parallel architectures, deterministic latency, throughput-per-watt that ships.' },
  { name: 'Reliable', body: 'Verification-first design. Heritage you can audit, not heritage you have to take on faith.' },
  { name: 'Robust', body: 'Built for orbits, factory floors, and defense supply chains — not a controlled bench.' },
]
</script>

<template>
  <HeroEarth />

  <HardwareAssembly />

  <!-- VALUES -->
  <section class="section section--tight">
    <div class="container cols">
      <div v-for="v in values" :key="v.name">
        <h3>{{ v.name }}.</h3>
        <p>{{ v.body }}</p>
      </div>
    </div>
  </section>

  <!-- PRODUCTS -->
  <section class="section section--ruled">
    <div class="container">
      <div class="section-head">
        <h2>One vendor for AI, security, and comms IP.</h2>
        <p>
          Our IP catalogue covers the three blocks every modern payload, robot, and edge product
          ends up integrating, usually from three different vendors.
        </p>
      </div>

      <p v-if="loading" class="status">Loading the catalogue…</p>
      <LoadError
        v-else-if="error"
        message="We couldn't load the IP catalogue."
        @retry="load"
      />
      <ul v-else class="ruled">
        <ProductCard v-for="p in products" :key="p.slug" :product="p" />
      </ul>
    </div>
  </section>

  <!-- PROOF -->
  <section class="section section--ruled">
    <div class="container proof">
      <div>
        <h2>Our IP has flown.<br />Yours can too.</h2>
        <p>
          The founding team spent two years inside the SSPACE lab at IIST building computation
          systems for satellites. The IP that flew on those missions is the same IP we're
          productising for the open market.
        </p>
        <RouterLink to="/about" class="btn btn--ghost">Read our story</RouterLink>
      </div>
      <dl class="ruled proof__facts">
        <div v-for="h in heritage" :key="h.label">
          <dt class="mono">{{ h.figure }}</dt>
          <dd>{{ h.label }}</dd>
        </div>
      </dl>
    </div>
  </section>

  <!-- BLOG -->
  <section class="section section--ruled">
    <div class="container">
      <div class="section-head section-head--row">
        <h2>Notes from the lab.</h2>
        <RouterLink to="/blog">All insights</RouterLink>
      </div>

      <p v-if="loading" class="status">Loading posts…</p>
      <LoadError
        v-else-if="error"
        message="We couldn't load the latest posts."
        @retry="load"
      />
      <ul v-else class="ruled">
        <PostRow v-for="post in posts" :key="post.slug" :post="post" />
      </ul>
    </div>
  </section>

  <CtaBand
    title="Start an evaluation."
    text="One business-day reply. Conversations land with an engineer, not a sales rep."
  />
</template>

<style scoped>
.section-head--row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--space-5);
  margin-bottom: var(--space-6);
}
.section-head--row h2 { margin: 0; }
.section-head--row a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  font-weight: var(--weight-medium);
  white-space: nowrap;
}

.proof {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
  gap: var(--space-8);
  align-items: center;
}
.proof p { margin-bottom: var(--space-5); }
.proof__facts > div {
  display: grid;
  grid-template-columns: 72px 1fr;
  align-items: baseline;
  gap: var(--space-4);
  padding: var(--space-4) 0;
}
.proof__facts dt { font-size: var(--text-xl); color: var(--color-text); }
.proof__facts dd { margin: 0; color: var(--color-text-muted); }
@media (max-width: 899.98px) {
  .proof { grid-template-columns: 1fr; gap: var(--space-6); }
}
</style>
