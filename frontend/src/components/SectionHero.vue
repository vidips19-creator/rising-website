<script setup>
// `eyebrow` is still accepted so existing callers don't break, but it is no
// longer rendered: it only repeated the active nav item above the title.
defineProps({
  eyebrow: String,
  title: String,
  subtitle: String,
})
</script>

<template>
  <section class="page-hero">
    <div class="container">
      <h1>{{ title }}</h1>
      <p v-if="subtitle" class="page-hero__sub">{{ subtitle }}</p>
    </div>
    <div class="selvedge" aria-hidden="true"></div>
  </section>
</template>

<style scoped>
.page-hero {
  padding: var(--space-9) 0 0;
}
.page-hero .selvedge { margin-top: var(--space-8); }
.page-hero h1 {
  max-width: 22ch;
  margin: 0;
}
.page-hero__sub {
  font-size: var(--text-md);
  max-width: 62ch;
  margin: var(--space-5) 0 0;
}
@media (max-width: 767.98px) {
  .page-hero { padding: var(--space-8) 0 0; }
  .page-hero .selvedge { margin-top: var(--space-7); }
}
</style>
