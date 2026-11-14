<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { api } from '@/api/client'
import LoadError from '@/components/LoadError.vue'
import CtaBand from '@/components/CtaBand.vue'
import { useSeo, SITE_URL } from '@/composables/useSeo'

const route = useRoute()
const product = ref(null)
const loading = ref(true)
const notFound = ref(false)
const error = ref(false)

async function load(slug) {
  loading.value = true
  notFound.value = false
  error.value = false
  try {
    product.value = await api.getProduct(slug)
  } catch (e) {
    // Only a real 404 means the product is gone; anything else (API down,
    // 500, network) is a load failure and shouldn't claim it never existed.
    if (e.response?.status === 404) notFound.value = true
    else error.value = true
  } finally {
    loading.value = false
  }
}

onMounted(() => load(route.params.slug))
watch(() => route.params.slug, (s) => s && load(s))

useSeo(() => {
  const p = product.value
  if (!p) return null
  return {
    title: `${p.name} — RisingCompute`,
    description: p.tagline || p.summary,
    canonical: `/products/${p.slug}`,
    ogType: 'product',
    jsonLd: [
      {
        '@context': 'https://schema.org',
        '@type': 'Product',
        name: p.name,
        description: p.summary,
        category: p.category_label,
        url: `${SITE_URL}/products/${p.slug}`,
        image: `${SITE_URL}/og-image.png`,
        brand: { '@type': 'Organization', name: 'RisingCompute' },
        manufacturer: { '@id': `${SITE_URL}/#organization` },
      },
      // Lets Google render a Home > Products > <core> trail in results
      // instead of a bare URL.
      {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'Home', item: SITE_URL },
          { '@type': 'ListItem', position: 2, name: 'Products', item: `${SITE_URL}/products` },
          { '@type': 'ListItem', position: 3, name: p.name, item: `${SITE_URL}/products/${p.slug}` },
        ],
      },
    ],
  }
})

const interestMap = {
  ai: 'ai-ip',
  security: 'security-ip',
  comms: 'comms-ip',
  asic: 'custom-asic',
}
const contactInterest = computed(() => interestMap[product.value?.category] || 'other')
</script>

<template>
  <div v-if="loading" class="container section"><p class="status">Loading this core…</p></div>

  <div v-else-if="error" class="container section">
    <LoadError message="We couldn't load this product." @retry="load(route.params.slug)" />
  </div>

  <section v-else-if="notFound" class="section">
    <div class="container">
      <h1>We don't have a product at this address.</h1>
      <p>It may have been renamed. The full catalogue lists every core we license.</p>
      <RouterLink to="/products" class="btn btn--ghost">See all products</RouterLink>
    </div>
  </section>

  <template v-else>
    <!-- HERO -->
    <section class="product-hero">
      <div class="container">
        <RouterLink to="/products" class="link-back"><span aria-hidden="true">←&nbsp;</span>All products</RouterLink>
        <p class="meta product-hero__cat">{{ product.category_label }}</p>
        <h1>{{ product.name }}</h1>
        <p class="product-hero__tagline">{{ product.tagline }}</p>
        <div class="product-hero__cta">
          <RouterLink :to="{ path: '/contact', query: { interest: contactInterest } }" class="btn btn--primary">
            {{ product.primary_cta_label }}
          </RouterLink>
          <RouterLink :to="{ path: '/contact', query: { interest: contactInterest } }" class="btn btn--ghost">
            Request datasheet
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- OVERVIEW + BENEFITS -->
    <section class="section section--tight">
      <div class="container overview">
        <div>
          <p class="overview__lead">{{ product.summary }}</p>
          <p>{{ product.description }}</p>
        </div>

        <aside class="panel" v-if="product.benefits?.length">
          <h2 class="overview__h">Benefits</h2>
          <ul class="ruled benefits">
            <li v-for="b in product.benefits" :key="b">{{ b }}</li>
          </ul>
        </aside>
      </div>
    </section>

    <!-- FEATURES -->
    <section class="section section--tight section--ruled" v-if="product.features?.length">
      <div class="container split">
        <h2>What's included</h2>
        <ul class="ruled features">
          <li v-for="f in product.features" :key="f">{{ f }}</li>
        </ul>
      </div>
    </section>

    <!-- SPECS -->
    <section class="section section--tight section--ruled" v-if="product.spec_table?.length">
      <div class="container split">
        <h2>Specifications</h2>
        <div>
          <dl class="specs">
            <div v-for="row in product.spec_table" :key="row.label" class="spec-row">
              <dt>{{ row.label }}</dt>
              <dd class="mono">{{ row.value }}</dd>
            </div>
          </dl>
          <p class="meta spec-note">
            Full numbers, gate counts, and target-node performance are disclosed under NDA.
          </p>
        </div>
      </div>
    </section>

    <CtaBand
      :title="`Evaluate the ${product.name}.`"
      text="Get a datasheet, a reference design, and a 30-minute architect call."
      :to="{ path: '/contact', query: { interest: contactInterest } }"
      :label="product.primary_cta_label"
    />
  </template>
</template>

<style scoped>
.product-hero {
  padding: var(--space-7) 0 var(--space-8);
  border-bottom: 1px solid var(--color-border-soft);
}
.product-hero__cat { margin: var(--space-5) 0 var(--space-2); }
.product-hero h1 { margin: 0; }
.product-hero__tagline {
  color: var(--color-text);
  font-size: var(--text-lg);
  line-height: 1.4;
  max-width: 44ch;
  margin: var(--space-4) 0 0;
}
.product-hero__cta { display: flex; gap: var(--space-3); flex-wrap: wrap; margin-top: var(--space-6); }

.overview {
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr);
  gap: var(--space-8);
  align-items: start;
}
.overview__lead { font-size: var(--text-lg); line-height: 1.5; color: var(--color-text); }
.overview__h { font-size: var(--text-md); letter-spacing: -0.01em; margin-bottom: var(--space-4); }
.benefits li, .features li {
  padding: var(--space-3) 0;
  color: var(--color-text-muted);
}
.benefits { border-top-color: var(--color-border); }
.benefits li:last-child { border-bottom: 0; padding-bottom: 0; }
.features li { color: var(--color-text); padding: var(--space-4) 0; }
@media (max-width: 899.98px) {
  .overview { grid-template-columns: 1fr; gap: var(--space-6); }
}

.specs {
  margin: 0;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background: var(--color-surface);
  overflow: hidden;
}
.spec-row {
  display: grid;
  grid-template-columns: 180px 1fr;
  gap: var(--space-4);
  padding: var(--space-4) var(--space-5);
  border-top: 1px solid var(--color-border);
}
.spec-row:first-child { border-top: 0; }
.spec-row dt { color: var(--color-text-muted); }
.spec-row dd { margin: 0; color: var(--color-text); font-size: var(--text-sm); line-height: 1.75; }
@media (max-width: 767.98px) {
  .spec-row { grid-template-columns: 1fr; gap: var(--space-1); }
}
.spec-note { margin: var(--space-3) 0 0; }
</style>
