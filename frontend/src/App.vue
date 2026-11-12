<script setup>
import { onMounted } from 'vue'
import TheHeader from '@/components/TheHeader.vue'
import TheFooter from '@/components/TheFooter.vue'

onMounted(() => {
  // --- Magnetic Buttons Effect ---
  document.addEventListener('mousemove', (e) => {
    const buttons = document.querySelectorAll('.btn')
    buttons.forEach((btn) => {
      const rect = btn.getBoundingClientRect()
      const x = e.clientX - (rect.left + rect.width / 2)
      const y = e.clientY - (rect.top + rect.height / 2)
      
      const distance = Math.sqrt(x * x + y * y)
      if (distance < 100) {
        btn.style.transform = `translate(${x * 0.25}px, ${y * 0.25}px)`
      } else {
        btn.style.transform = 'translate(0px, 0px)'
      }
    })
  })

  // --- Scroll Reveal Animation Observer ---
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('active')
      }
    })
  }, { threshold: 0.15 })

  document.querySelectorAll('.reveal').forEach((el) => observer.observe(el))
})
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