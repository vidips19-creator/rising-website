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
  title: 'About RisingCompute: the engineers who weave flight code by hand',
  description: 'RisingCompute is a small team of engineers in Surat who write RTL and flight software by hand. Their code has executed in orbit on five-plus flight packages and spacecraft, and runs on more than ₹50 crore of infrastructure.',
  canonical: '/about',
}))

const values = [
  { name: 'Written by hand', body: 'Every line has an author who can explain why it is there. Nothing in a delivery was generated and waved through.' },
  { name: 'Proven before sold', body: 'Verification first, and a flight record behind it. Documentation an integrator can actually use.' },
  { name: 'Ours to answer for', body: 'When you buy a block from us you buy the people who wrote it. The same engineers pick up when you call.' },
]
</script>

<template>
  <SectionHero
    title="Experienced hands, weaving digital code in an age of mass-produced junk."
    subtitle="RisingCompute writes RTL and flight software the slow way: by hand, by engineers whose code has already executed in orbit. The founders met in the SSPACE lab at IIST and brought that standard out into the open."
  />

  <!-- STORY -->
  <section class="section section--tight">
    <div class="container split">
      <h2>Why we still weave by hand.</h2>
      <div class="story">
        <p>
          RisingCompute began in 2026 inside the SSPACE lab at IIST, where our founding
          team spent two years building computation systems for satellites: IP that has
          since flown in space.
        </p>
        <p>
          Since then our code has executed in orbit on five-plus flight packages and
          spacecraft, and has been deployed on more than ₹50 crore of infrastructure.
          Working at that level teaches you what a single wrong line costs when nobody
          can reach the hardware to fix it.
        </p>
        <p>
          Code has become cheap. A model will write flight software for the price of a
          subscription, and an intern will paste it in. We started RisingCompute for the
          teams who cannot afford that bargain: an aerospace OEM, a robotics startup, or
          a defence electronics lab that needs a block it never has to think about again.
          You are not buying RTL from us. You are buying the reliability.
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
        <h2>How the work is done.</h2>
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
    title="Talk to the people who wrote it."
    text="You reach the founders directly. Engineering-first conversations only."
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
