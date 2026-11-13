<script setup>
import { RouterLink } from 'vue-router'

// The closing call-to-action shared by every page: one heading, one line of
// what happens next, one button.
defineProps({
  title: { type: String, required: true },
  text: String,
  to: { type: [String, Object], default: '/contact' },
  label: { type: String, default: 'Talk to us' },
})
</script>

<template>
  <section class="cta">
    <div class="container cta__inner">
      <div>
        <h2>{{ title }}</h2>
        <p v-if="text">{{ text }}</p>
      </div>
      <RouterLink :to="to" class="btn btn--primary">{{ label }}</RouterLink>
    </div>
  </section>
</template>

<style scoped>
.cta {
  border-top: 1px solid var(--color-border-soft);
  padding: var(--space-8) 0;
}
.cta__inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-6);
}
.cta h2 { margin: 0; }
.cta p { margin: var(--space-3) 0 0; font-size: var(--text-md); }
@media (max-width: 767.98px) {
  .cta { padding: var(--space-7) 0; }
  .cta__inner { flex-direction: column; align-items: flex-start; gap: var(--space-5); }
}
</style>
