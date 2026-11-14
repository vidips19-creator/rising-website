<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { api } from '@/api/client'
import LoadError from '@/components/LoadError.vue'
import { useSeo, SITE_URL } from '@/composables/useSeo'

const route = useRoute()
const post = ref(null)
const loading = ref(true)
const notFound = ref(false)
const error = ref(false)

async function load(slug) {
  loading.value = true
  notFound.value = false
  error.value = false
  try {
    post.value = await api.getPost(slug)
  } catch (e) {
    // Only a real 404 means the post is gone; anything else (API down,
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
  const p = post.value
  if (!p) return null
  return {
    title: `${p.title} — RisingCompute`,
    description: p.excerpt,
    canonical: `/blog/${p.slug}`,
    ogType: 'article',
    jsonLd: [
      {
        '@context': 'https://schema.org',
        '@type': 'BlogPosting',
        headline: p.title,
        description: p.excerpt,
        url: `${SITE_URL}/blog/${p.slug}`,
        mainEntityOfPage: `${SITE_URL}/blog/${p.slug}`,
        image: `${SITE_URL}/og-image.png`,
        datePublished: p.published_at,
        dateModified: p.published_at,
        author: { '@type': 'Person', name: p.author_name },
        publisher: { '@id': `${SITE_URL}/#organization` },
      },
      {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'Home', item: SITE_URL },
          { '@type': 'ListItem', position: 2, name: 'Insights', item: `${SITE_URL}/blog` },
          { '@type': 'ListItem', position: 3, name: p.title, item: `${SITE_URL}/blog/${p.slug}` },
        ],
      },
    ],
  }
})

function fmtDate(iso) {
  try { return new Date(iso).toLocaleDateString('en-IN', { year: 'numeric', month: 'short', day: 'numeric' }) }
  catch { return iso }
}
</script>

<template>
  <div v-if="loading" class="container section"><p class="status">Loading this post…</p></div>

  <div v-else-if="error" class="container section">
    <LoadError message="We couldn't load this post." @retry="load(route.params.slug)" />
  </div>

  <section v-else-if="notFound" class="section">
    <div class="container">
      <h1>We don't have a post at this address.</h1>
      <p>It may have been renamed. Every published note is listed under Insights.</p>
      <RouterLink to="/blog" class="btn btn--ghost">See all insights</RouterLink>
    </div>
  </section>

  <article v-else class="post-page">
    <header class="post-page__head">
      <div class="container post-page__col">
        <RouterLink to="/blog" class="link-back"><span aria-hidden="true">←&nbsp;</span>All insights</RouterLink>
        <p class="meta post-page__cat">{{ post.category_label }}</p>
        <h1>{{ post.title }}</h1>
        <p class="meta post-page__meta">
          <span>{{ post.author_name }}</span>
          <time :datetime="post.published_at">{{ fmtDate(post.published_at) }}</time>
          <span>{{ post.read_time_minutes }} min read</span>
        </p>
      </div>
    </header>

    <div class="container post-page__col post-page__body">
      <p class="post-page__excerpt">{{ post.excerpt }}</p>
      <!-- Body is markdown-ish; for v1 we render double-newline paragraphs and "## " headings -->
      <div class="prose">
        <template v-for="(para, idx) in post.body.split(/\n\n+/)" :key="idx">
          <h2 v-if="para.startsWith('## ')">{{ para.replace(/^##\s*/, '') }}</h2>
          <p v-else>{{ para }}</p>
        </template>
      </div>
    </div>

    <div class="container post-page__col">
      <div class="post-page__footer">
        <RouterLink to="/blog" class="btn btn--ghost">More insights</RouterLink>
        <RouterLink to="/contact" class="btn btn--primary">Talk to us</RouterLink>
      </div>
    </div>
  </article>
</template>

<style scoped>
/* One reading column, shared by the header, body and footer. */
.post-page__col > * { max-width: 760px; }

.post-page__head {
  padding: var(--space-7) 0 var(--space-7);
  border-bottom: 1px solid var(--color-border-soft);
}
.post-page__cat { margin: var(--space-5) 0 var(--space-2); }
.post-page__head h1 { margin: 0; }
.post-page__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0 var(--space-5);
  margin: var(--space-5) 0 0;
}

.post-page__body { padding-top: var(--space-7); padding-bottom: var(--space-7); }
.post-page__excerpt {
  font-size: var(--text-lg);
  line-height: 1.5;
  color: var(--color-text);
  margin-bottom: var(--space-6);
}
.prose h2 { font-size: var(--text-xl); margin: var(--space-7) 0 var(--space-3); }
.prose p { font-size: var(--text-md); line-height: 1.6; }

.post-page__footer {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-3);
  padding: var(--space-6) 0 var(--space-8);
  border-top: 1px solid var(--color-border-soft);
}
</style>
