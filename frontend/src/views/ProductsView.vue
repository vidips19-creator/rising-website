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
  title: 'Handwoven IP cores for space, AI & robotics: RisingCompute',
  description: 'Three hand-written, production-bound semiconductor IP cores for satellite payloads, defence electronics, and robotics: AI inference, hardware cryptography, and SpaceWire/CAN/UART communication blocks. FPGA and ASIC portable, quote-based licensing.',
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
    title="Three cores off the loom."
    subtitle="AI inference, cryptography, and communication, each written by hand by engineers with code in orbit. Quote-based licensing. Datasheets and evaluation kits on request."
  />

  <section class="section section--tight">
    <div class="container">
      <p v-if="loading" class="status">Loading the catalogue…</p>
      <LoadError
        v-else-if="error"
        message="We couldn't load the IP catalogue."
        @retry="load"
      />
      <ul v-else class="ruled">
        <ProductCard v-for="p in products" :key="p.slug" :product="p" />
      </ul>

      <div class="custom">
        <p>Need a block woven to order, or a full ASIC service?</p>
        <RouterLink :to="{ path: '/contact', query: { interest: 'custom-asic' } }" class="btn btn--ghost">
          Ask about custom work
        </RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.custom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-4);
  margin-top: var(--space-7);
}
.custom p { margin: 0; font-size: var(--text-md); }
</style>
