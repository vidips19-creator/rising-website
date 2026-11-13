<script setup>
import { RouterLink } from 'vue-router'
import { useSeo } from '@/composables/useSeo'

useSeo(() => ({
  title: 'Not found — RisingCompute',
  description: 'The page you are looking for does not exist.',
  noindex: true,
}))
</script>

<template>
  <section class="section nf">
    <div class="container">
      <p class="meta mono">404</p>
      <h1>Lost in orbit.</h1>
      <p>There's no page at this address. These will get you back on course.</p>
      <div class="nf__cta">
        <RouterLink to="/" class="btn btn--primary">Go to the homepage</RouterLink>
        <RouterLink to="/products" class="btn btn--ghost">See the products</RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.nf { min-height: 60vh; display: flex; align-items: center; }
.nf .meta { margin-bottom: var(--space-3); }
.nf h1 { font-size: clamp(var(--text-3xl), 7vw, var(--text-5xl)); }
.nf__cta { display: flex; gap: var(--space-3); flex-wrap: wrap; margin-top: var(--space-6); }
</style>
