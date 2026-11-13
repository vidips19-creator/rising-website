<script setup>
import { RouterLink } from 'vue-router'

// One row of the insights list. The whole row is the link.
defineProps({
  post: { type: Object, required: true },
})

function fmtDate(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  return Number.isNaN(d.getTime())
    ? iso
    : d.toLocaleDateString('en-IN', { year: 'numeric', month: 'short', day: 'numeric' })
}
</script>

<template>
  <li>
    <RouterLink :to="`/blog/${post.slug}`" class="post">
      <p class="meta post__meta">
        <span>{{ post.category_label }}</span>
        <time v-if="post.published_at" :datetime="post.published_at">{{ fmtDate(post.published_at) }}</time>
      </p>
      <div class="post__body">
        <h3>{{ post.title }}</h3>
        <p>{{ post.excerpt }}</p>
      </div>
      <p class="meta post__by">
        <span>{{ post.author_name }}</span>
        <span>{{ post.read_time_minutes }} min read</span>
      </p>
    </RouterLink>
  </li>
</template>

<style scoped>
.post {
  display: grid;
  grid-template-columns: 160px minmax(0, 1fr) 160px;
  gap: var(--space-6);
  align-items: start;
  padding: var(--space-6) 0;
  color: var(--color-text);
}
.post h3 { margin: 0 0 var(--space-2); font-size: var(--text-xl); max-width: 30ch; }
.post__body p { margin: 0; }
.post .meta { margin: 0; display: flex; flex-direction: column; gap: var(--space-1); line-height: 1.8; }
.post__meta span { color: var(--color-text-muted); }
.post__by { text-align: right; }
@media (hover: hover) {
  .post:hover h3 { color: var(--color-accent); }
}
@media (max-width: 899.98px) {
  .post { grid-template-columns: 1fr; gap: var(--space-2); padding: var(--space-5) 0; }
  .post .meta { flex-direction: row; flex-wrap: wrap; gap: 0 var(--space-4); }
  .post__by { text-align: left; }
}
</style>
