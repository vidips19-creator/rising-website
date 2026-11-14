<script setup>
defineProps({
  founder: {
    type: Object,
    required: true,
  },
})

function initials(name) {
  return name.split(' ').map(p => p[0]).slice(0, 2).join('').toUpperCase()
}
</script>

<template>
  <article class="founder">
    <div class="founder__avatar" :aria-hidden="!founder.photo_url">
      <img v-if="founder.photo_url" :src="founder.photo_url" :alt="founder.name" />
      <span v-else>{{ initials(founder.name) }}</span>
    </div>
    <h3 class="founder__name">{{ founder.name }}</h3>
    <p class="founder__role">{{ founder.role }}</p>
    <p class="founder__bio">{{ founder.bio }}</p>
    <p class="meta founder__domain">{{ founder.domain }}</p>
    <a v-if="founder.linkedin_url" :href="founder.linkedin_url" target="_blank" rel="noopener" class="founder__link">
      {{ founder.name.split(' ')[0] }} on LinkedIn
    </a>
  </article>
</template>

<style scoped>
.founder__avatar {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-muted);
  font-weight: var(--weight-medium);
  overflow: hidden;
  margin-bottom: var(--space-4);
}
.founder__avatar img {
  width: 100%; height: 100%; object-fit: cover;
}
.founder .founder__name { margin: 0 0 var(--space-1); }
.founder .founder__role { color: var(--color-text); margin: 0 0 var(--space-3); }
.founder .founder__bio { margin: 0 0 var(--space-3); }
.founder .founder__domain { margin: 0; }
.founder__link {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  margin-top: var(--space-2);
}
</style>
