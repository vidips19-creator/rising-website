<script setup>
import TheHeader from '@/components/TheHeader.vue'
import TheFooter from '@/components/TheFooter.vue'
</script>

<template>
  <TheHeader />
  <main>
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
</style>
