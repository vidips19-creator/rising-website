<script setup>
import { onMounted, ref } from 'vue'
import { api } from '@/api/client'
import SectionHero from '@/components/SectionHero.vue'
import FounderCard from '@/components/FounderCard.vue'
import LoadError from '@/components/LoadError.vue'
import CtaBand from '@/components/CtaBand.vue'
import { useSeo } from '@/composables/useSeo'

const founders = ref([])
const loading = ref(true)
const error = ref(false)

async function load() {
  loading.value = true
  error.value = false
  try { founders.value = await api.listFounders() }
  catch (e) { error.value = true }
  finally { loading.value = false }
}

onMounted(load)

useSeo(() => ({
  title: 'About RisingCompute — satellite compute engineers, Surat & IIST',
  description: 'RisingCompute designs space-grade compute IP cores for AI, satellites, and robotics. The founding team built flight computation systems in the SSPACE lab at IIST before licensing the same IP on the open market.',
  canonical: '/about',
}))

const values = [
  { name: 'Fast', body: 'We measure things. We ship blocks. We don\'t hide behind roadmaps.' },
  { name: 'Reliable', body: 'Verification-first. Documentation that an integrator can actually use.' },
  { name: 'Robust', body: 'Designed for orbits and factory floors — robustness is the baseline, not a feature.' },
]
</script>

<template>
  <SectionHero
    title="Built by a satellite-software team, for everyone who needs that compute."
    subtitle="RisingCompute designs parallel hardware architectures and IP cores for AI, space, and robotics. The founders met in the SSPACE lab at IIST, and brought the same standards out into the open."
  />

  <!-- STORY -->
  <section class="section section--tight">
    <div class="container split">
      <h2>Closing the compute gap.</h2>
      <div class="story">
        <p>
          RisingCompute began in 2026 inside the SSPACE lab at IIST, where our founding
          team spent two years building computation systems for satellites: IP that has
          since flown in space.
        </p>
        <p>
          Working at that level taught us something simple: the difference between what a
          research team can do with AI and what most engineers and companies can do comes
          down to the compute they have access to. We started RisingCompute to close that
          gap. By building parallel hardware architectures and reusable IP cores, we make
          accelerated compute scalable and easy to integrate, so an aerospace OEM, a
          robotics startup, or a defense electronics lab can get research-grade
          performance without rebuilding the stack from scratch.
        </p>
      </div>
    </div>
  </section>

  <!-- FOUNDERS -->
  <section class="section section--tight section--ruled">
    <div class="container">
      <div class="section-head">
        <h2>Three engineers. One full stack.</h2>
        <p>
          Every founder owns a clear technical domain. Together we cover system architecture
          down to silicon.
        </p>
      </div>

      <p v-if="loading" class="status">Loading founder profiles…</p>
      <LoadError
        v-else-if="error"
        message="We couldn't load the founder profiles."
        @retry="load"
      />
      <div v-else class="cols">
        <FounderCard v-for="f in founders" :key="f.name" :founder="f" />
      </div>
    </div>
  </section>

  <!-- VALUES -->
  <section class="section section--tight section--ruled">
    <div class="container">
      <div class="section-head">
        <h2>Fast. Reliable. Robust.</h2>
      </div>
      <div class="cols">
        <div v-for="v in values" :key="v.name">
          <h3>{{ v.name }}</h3>
          <p>{{ v.body }}</p>
        </div>
      </div>
    </div>
  </section>

  <!-- FACTS -->
  <section class="section section--tight section--ruled">
    <div class="container split">
      <h2>Company facts</h2>
      <dl class="ruled facts">
        <div>
          <dt>Where we are</dt>
          <dd><strong>Surat, Gujarat.</strong> Primary office and engineering team.</dd>
        </div>
        <div>
          <dt>Incubation</dt>
          <dd><strong>Awaiting incubation at STIIC, IIST.</strong> The Space Technology Incubation &amp; Innovation Cell.</dd>
        </div>
        <div>
          <dt>Stage</dt>
          <dd><strong>Pre-revenue.</strong> Founded 2026. Three IP cores in customer-ready testing.</dd>
        </div>
      </dl>
    </div>
  </section>

  <CtaBand
    title="Work with us."
    text="Talk to the founders directly. Engineering-first conversations only."
  />
</template>

<style scoped>
.story p { font-size: var(--text-md); }
.story p:last-child { margin-bottom: 0; }

.facts { margin: 0; }
.facts > div {
  display: grid;
  grid-template-columns: 180px 1fr;
  gap: var(--space-4);
  padding: var(--space-4) 0;
}
.facts dt { color: var(--color-text-dim); }
.facts dd { margin: 0; color: var(--color-text-muted); }
.facts dd strong { color: var(--color-text); font-weight: var(--weight-medium); }
@media (max-width: 767.98px) {
  .facts > div { grid-template-columns: 1fr; gap: var(--space-1); }
}
</style>
