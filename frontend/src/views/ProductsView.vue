<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api } from '@/api/client'
import SectionHero from '@/components/SectionHero.vue'
import ProductCard from '@/components/ProductCard.vue'
import LoadError from '@/components/LoadError.vue'
import { useSeo, SITE_URL } from '@/composables/useSeo'

const products = ref([])
const loading = ref(true)
const error = ref(false)

async function load() {
  loading.value = true
  error.value = false
  try { products.value = await api.listProducts() }
  catch (e) { error.value = true }
  finally { loading.value = false }
}

onMounted(load)

useSeo(() => ({
  title: 'Compute IP cores for space, AI & robotics — RisingCompute',
  description: 'Three production-bound semiconductor IP cores for satellite payloads, defence electronics, and robotics: AI inference, hardware cryptography, and SpaceWire/CAN/UART communication blocks. FPGA and ASIC portable, quote-based licensing.',
  canonical: '/products',
  jsonLd: products.value.length ? {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    itemListElement: products.value.map((p, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      url: `${SITE_URL}/products/${p.slug}`,
      name: p.name,
    })),
  } : undefined,
}))
</script>

<template>
  <SectionHero
    eyebrow="Products"
    title="IP cores for AI, space, and robotics."
    subtitle="Three production-bound blocks. Quote-based licensing. Datasheets and evaluation kits on request."
  />

  <section class="section">
    <div class="container">
      <div v-if="loading" class="dim mono">Loading…</div>
      <LoadError
        v-else-if="error"
        message="We couldn't load the IP catalogue just now."
        @retry="load"
      />
      <div v-else class="grid grid--3">
        <ProductCard v-for="p in products" :key="p.slug" :product="p" />
      </div>

      <div class="cta-inline">
        <p class="muted">Looking for a custom block or full ASIC service?</p>
        <RouterLink to="/contact" class="btn btn--ghost">Start a conversation →</RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.cta-inline {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin-top: var(--space-7);
  padding: var(--space-5);
  border: 1px dashed var(--color-border);
  border-radius: var(--radius-lg);
}
@media (max-width: 640px) { .cta-inline { flex-direction: column; align-items: flex-start; } }
.cta-inline p { margin: 0; }
</style>
