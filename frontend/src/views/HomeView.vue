<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api } from '@/api/client'
import HeroLoom from '@/components/HeroLoom.vue'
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
  title: 'RisingCompute: handwoven RTL and flight software for satellites, AI & robotics',
  description: 'In the age of the powerloom, buy the handwoven. RTL IP cores and flight software written line by line by engineers whose code has executed in orbit on five-plus flight packages and spacecraft.',
  canonical: '/',
}))

// The same four questions, asked of both kinds of code.
const comparison = [
  {
    ask: 'Who wrote it',
    loom: 'A prompt, or whoever was free that sprint and will reach for a prompt next quarter.',
    hand: 'Engineers who have written code for five-plus flight packages and spacecraft.',
  },
  {
    ask: 'Where it has run',
    loom: 'A simulator, on a good day.',
    hand: 'In orbit, and on more than ₹50 crore of infrastructure on the ground.',
  },
  {
    ask: 'What it costs',
    loom: 'About ₹2,000.',
    hand: 'More than that. Far less than the ₹3 crore satellite it is protecting.',
  },
  {
    ask: 'Where you find the bug',
    loom: 'In orbit, where nobody can reach it.',
    hand: 'On our bench, before the code ever reaches you.',
  },
]

const record = [
  { figure: '5+', label: 'flight packages and spacecraft that have executed our code in orbit' },
  { figure: '₹50 Cr+', label: 'of infrastructure our code has been deployed on' },
  { figure: '100%', label: 'written and reviewed by hand, by the people who answer your email' },
]
</script>

<template>
  <HeroLoom />

  <!-- POWERLOOM vs HANDLOOM -->
  <section class="section">
    <div class="container">
      <div class="section-head">
        <h2>Junk code is now mass-produced. Ours is still made by hand.</h2>
        <p>
          Anyone can generate a thousand lines of Verilog before lunch. Very few people can
          tell you which of those lines will still be right after three years of radiation.
        </p>
      </div>

      <div class="versus" role="table" aria-label="Powerloom code compared with handwoven code">
        <div class="versus__row versus__head" role="row">
          <span role="columnheader">The question</span>
          <span role="columnheader">Powerloom code</span>
          <span role="columnheader">Handwoven by RisingCompute</span>
        </div>
        <div v-for="c in comparison" :key="c.ask" class="versus__row" role="row">
          <h3 role="rowheader">{{ c.ask }}</h3>
          <p role="cell" class="versus__loom">{{ c.loom }}</p>
          <p role="cell" class="versus__hand">{{ c.hand }}</p>
        </div>
      </div>
    </div>
  </section>

  <!-- RECORD -->
  <section class="section section--ruled">
    <div class="container record">
      <div>
        <h2>Trust the code that has already been there.</h2>
        <p>
          The expensive failures are never in the part that was reviewed twice. They are
          in the block someone's intern wrote, or generated, the week before tape-out.
          Rely on code with a flight record instead.
        </p>
        <RouterLink to="/about" class="btn btn--ghost">Read our record</RouterLink>
      </div>
      <dl class="ruled record__facts">
        <div v-for="r in record" :key="r.label">
          <dt>{{ r.figure }}</dt>
          <dd>{{ r.label }}</dd>
        </div>
      </dl>
    </div>
  </section>

  <!-- CATALOGUE -->
  <section class="section section--ruled">
    <div class="container">
      <div class="section-head">
        <h2>Don't buy RTL from us. Buy reliability.</h2>
        <p>
          Three cores come off our loom: AI inference, cryptography, and communication.
          What you are paying for is the part that doesn't show up in a file listing.
          Once it's RisingCompute, that block is one thing you can stop worrying about.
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

  <!-- WHY A LOOM -->
  <section class="section section--ruled">
    <div class="container split">
      <h2>The first program was a weaving pattern.</h2>
      <div class="loom">
        <p>
          In 1804 the Jacquard loom read its pattern from a chain of punched cards, and
          computing borrowed the idea for the next hundred and fifty years. A circuit is
          still a weave: signals for warp, logic for weft, and one dropped thread ruins
          the cloth.
        </p>
        <p>
          We work from Surat, a city that has woven for the world for centuries. The
          powerloom made cloth cheap. It never made the handloom's best work obsolete,
          and the people who need the best still know where to buy it.
        </p>
      </div>
    </div>
  </section>

  <!-- BLOG -->
  <section class="section section--ruled">
    <div class="container">
      <div class="section-head section-head--row">
        <h2>Notes from the loom.</h2>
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
    title="Put a flown block in your design."
    text="Tell us what you are building. An engineer who has shipped flight code replies within one business day."
    label="Start an evaluation"
  />
</template>

<style scoped>
.section-head h2 { max-width: 22ch; }

/* Comparison: three columns sharing hairlines. The handwoven column is the
   only one that carries the gold thread. */
.versus { border-top: 1px solid var(--color-border); }
.versus__row {
  display: grid;
  grid-template-columns: minmax(0, 0.7fr) minmax(0, 1fr) minmax(0, 1fr);
  gap: var(--space-6);
  padding: var(--space-5) 0;
  border-bottom: 1px solid var(--color-border-soft);
}
.versus__row:last-child { border-bottom-color: var(--color-border); }
.versus__head {
  padding: var(--space-3) 0;
  font-size: var(--text-sm);
  color: var(--color-text-dim);
}
.versus__head span:last-child { color: var(--color-accent); }
.versus__row h3 { margin: 0; font-size: var(--text-md); }
.versus__row p { margin: 0; }
.versus__loom { color: var(--color-text-dim); }
.versus__hand {
  color: var(--color-text);
  padding-left: var(--space-4);
  border-left: 2px solid var(--color-accent);
}
.versus__head span:last-child { padding-left: calc(var(--space-4) + 2px); }
@media (max-width: 767.98px) {
  .versus__head { display: none; }
  .versus__row { grid-template-columns: 1fr; gap: var(--space-2); }
  .versus__loom::before { content: 'Powerloom: '; }
  .versus__hand { margin-top: var(--space-2); }
}

.record {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
  gap: var(--space-8);
  align-items: center;
}
.record p { margin-bottom: var(--space-5); }
.record__facts { margin: 0; }
.record__facts > div {
  display: grid;
  grid-template-columns: 8.5rem 1fr;
  align-items: baseline;
  gap: var(--space-4);
  padding: var(--space-4) 0;
}
.record__facts dt {
  font-family: var(--font-display);
  font-weight: var(--weight-semibold);
  font-size: var(--text-2xl);
  line-height: 1.1;
  color: var(--color-accent);
}
.record__facts dd { margin: 0; color: var(--color-text-muted); }
@media (max-width: 899.98px) {
  .record { grid-template-columns: 1fr; gap: var(--space-6); }
}

.loom p { font-size: var(--text-md); }
.loom p:last-child { margin-bottom: 0; }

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

.sr-only {
  position: absolute;
  width: 1px; height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
</style>
