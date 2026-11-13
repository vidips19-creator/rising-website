<script setup>
import TheHeader from '@/components/TheHeader.vue'
import TheFooter from '@/components/TheFooter.vue'
</script>

<template>
  <a class="skip-link" href="#main">Skip to content</a>
  <TheHeader />
  <main id="main">
    <RouterView v-slot="{ Component, route }">
      <div :key="route.path" class="route-view">
        <component :is="Component" />
      </div>
    </RouterView>
  </main>
  <TheFooter />
</template>

<style scoped>
main {
  flex: 1;
  padding-top: var(--nav-height);
}
.skip-link {
  position: fixed;
  top: var(--space-2);
  left: var(--space-2);
  z-index: 100;
  padding: var(--space-3) var(--space-4);
  background: var(--color-accent);
  color: var(--color-accent-ink);
  border-radius: var(--radius-md);
  font-weight: var(--weight-medium);
  transform: translateY(-200%);
}
.skip-link:focus { transform: none; }
</style>
