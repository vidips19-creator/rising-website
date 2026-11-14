<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '@/api/client'
import SectionHero from '@/components/SectionHero.vue'
import LoadError from '@/components/LoadError.vue'
import PostRow from '@/components/PostRow.vue'
import { useSeo, SITE_URL } from '@/composables/useSeo'

const posts = ref([])
const loading = ref(true)
const error = ref(false)
const activeCategory = ref('all')

async function load() {
  loading.value = true
  error.value = false
  try { posts.value = await api.listPosts() }
  catch (e) { error.value = true }
  finally { loading.value = false }
}

onMounted(load)

useSeo(() => ({
  title: 'Insights on space compute & semiconductor IP — RisingCompute',
  description: 'Notes from the lab on onboard satellite computing, flight-heritage IP, INT8 AI inference at the edge, and building an Indian sovereign semiconductor IP stack.',
  canonical: '/blog',
  jsonLd: posts.value.length ? {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    itemListElement: posts.value.map((p, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      url: `${SITE_URL}/blog/${p.slug}`,
      name: p.title,
    })),
  } : undefined,
}))

const categories = computed(() => {
  const set = new Map()
  set.set('all', 'All')
  for (const p of posts.value) set.set(p.category, p.category_label)
  return Array.from(set, ([value, label]) => ({ value, label }))
})

const filtered = computed(() =>
  activeCategory.value === 'all'
    ? posts.value
    : posts.value.filter(p => p.category === activeCategory.value)
)
</script>

<template>
  <SectionHero
    title="Notes from the lab."
    subtitle="Engineering notes, architecture choices, and the occasional founder essay. Written by the team, not a content desk."
  />

  <section class="section section--tight">
    <div class="container">
      <div class="filters" v-if="categories.length > 2" role="group" aria-label="Filter by topic">
        <button
          v-for="c in categories"
          :key="c.value"
          type="button"
          class="filter"
          :class="{ 'filter--active': activeCategory === c.value }"
          :aria-pressed="activeCategory === c.value"
          @click="activeCategory = c.value"
        >
          {{ c.label }}
        </button>
      </div>

      <p v-if="loading" class="status">Loading posts…</p>
      <LoadError
        v-else-if="error"
        message="We couldn't load the insights feed."
        @retry="load"
      />
      <p v-else-if="!posts.length" class="status">Nothing published yet. The first notes are on their way.</p>
      <ul v-else class="ruled">
        <PostRow v-for="post in filtered" :key="post.slug" :post="post" />
      </ul>
    </div>
  </section>
</template>

<style scoped>
.filters {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
  margin-bottom: var(--space-6);
}
.filter {
  min-height: 44px;
  padding: 0 var(--space-4);
  background: transparent;
  border: 1px solid var(--color-border);
  color: var(--color-text-muted);
  border-radius: var(--radius-md);
  font-family: var(--font-sans);
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  cursor: pointer;
  transition: border-color var(--transition-fast), color var(--transition-fast), background-color var(--transition-fast);
}
.filter:hover { border-color: var(--color-accent); color: var(--color-text); }
.filter--active {
  background: var(--color-surface);
  border-color: var(--color-accent);
  color: var(--color-text);
}
</style>
