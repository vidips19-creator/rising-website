<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api } from '@/api/client'
import SectionHero from '@/components/SectionHero.vue'
import LoadError from '@/components/LoadError.vue'
import { useSeo } from '@/composables/useSeo'

const jobs = ref([])
const loading = ref(true)
const error = ref(false)

async function load() {
  loading.value = true
  error.value = false
  try { jobs.value = await api.listJobs() }
  catch (e) { error.value = true }
  finally { loading.value = false }
}

onMounted(load)

useSeo(() => ({
  title: 'Careers: RTL, verification & DSP roles at RisingCompute',
  description: "Learn to write code that flies. VLSI, RTL, verification, and DSP roles on hand-written, space-grade compute IP: founder-led engineering, real flight-heritage work, and ownership over a block, not a sliver.",
  canonical: '/careers',
  jsonLd: jobs.value.length ? {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    itemListElement: jobs.value.map((j, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      item: {
        '@type': 'JobPosting',
        title: j.title,
        description: j.description,
        datePosted: j.posted_at,
        employmentType: j.employment_type,
        jobLocationType: j.location,
        hiringOrganization: { '@type': 'Organization', name: 'RisingCompute' },
      },
    })),
  } : undefined,
}))

function fmtDate(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  return Number.isNaN(d.getTime())
    ? iso
    : d.toLocaleDateString('en-IN', { year: 'numeric', month: 'short', day: 'numeric' })
}
</script>

<template>
  <SectionHero
    title="Learn the craft. Write code that flies."
    subtitle="We're a small founding team in Surat and at IIST, and we write every line by hand. The bar is high; so is the autonomy. If you want to understand your RTL well enough to sign your name to it, we should talk."
  />

  <section class="section section--tight">
    <div class="container cols cols--2 why">
      <div>
        <h2 class="col-h">Why us</h2>
        <ul class="ruled plain">
          <li>Founder-led engineering. You sit next to the people who decide what to build.</li>
          <li>A real apprenticeship. You write the code yourself, and someone who has flown code reviews it.</li>
          <li>Real flight-heritage work. Variants of our IP have flown.</li>
          <li>Ownership over a block, not a sliver.</li>
          <li>Equity for the first ten people.</li>
          <li>Surat HQ and an IIST presence, both real labs.</li>
        </ul>
      </div>
      <div>
        <h2 class="col-h">How we hire</h2>
        <ol class="ruled plain steps">
          <li><strong>Intro chat, 30 min.</strong> What you've shipped, what you want next.</li>
          <li><strong>Technical deep-dive, 90 min.</strong> A real problem from our stack.</li>
          <li><strong>Founder round.</strong> Values, autonomy, expectations.</li>
          <li><strong>Offer</strong> within a week.</li>
        </ol>
      </div>
    </div>
  </section>

  <section class="section section--tight section--ruled">
    <div class="container">
      <div class="section-head">
        <h2>Open roles</h2>
      </div>

      <p v-if="loading" class="status">Loading open roles…</p>
      <LoadError
        v-else-if="error"
        message="We couldn't load the open roles."
        @retry="load"
      />
      <div v-else-if="!jobs.length" class="panel empty">
        <p>
          No roles are posted right now. We still want to hear from VLSI, RTL,
          verification, and DSP engineers.
        </p>
        <RouterLink :to="{ path: '/contact', query: { interest: 'careers' } }" class="btn btn--primary">
          Introduce yourself
        </RouterLink>
      </div>
      <ul v-else class="ruled">
        <li v-for="j in jobs" :key="j.slug" class="job">
          <div>
            <h3>{{ j.title }}</h3>
            <p class="meta">{{ j.location_label }}, {{ j.employment_type }}. Posted {{ fmtDate(j.posted_at) }}.</p>
          </div>
          <RouterLink :to="{ path: '/contact', query: { interest: 'careers' } }" class="btn btn--ghost">
            Apply<span class="sr-only"> for {{ j.title }}</span>
          </RouterLink>
        </li>
      </ul>
    </div>
  </section>
</template>

<style scoped>
.why > * { border-top: 0; padding-top: 0; }
.plain { border-top-color: var(--color-border); }
.col-h { font-size: var(--text-xl); margin-bottom: var(--space-4); }
.plain li {
  padding: var(--space-3) 0;
  color: var(--color-text-muted);
}
.plain li:last-child { border-bottom: 0; }
.plain strong { color: var(--color-text); font-weight: var(--weight-medium); }
.steps { counter-reset: step; }
.steps li {
  counter-increment: step;
  position: relative;
  padding-left: var(--space-6);
}
.steps li::before {
  content: counter(step);
  position: absolute;
  left: 0;
  color: var(--color-text-dim);
  font-family: var(--font-mono);
}

.job {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-4);
  padding: var(--space-5) 0;
}
.job h3 { margin: 0 0 var(--space-1); }
.job .meta { margin: 0; }

.empty {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-5);
}
.empty p { margin: 0; max-width: 52ch; }

.sr-only {
  position: absolute;
  width: 1px; height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
</style>
