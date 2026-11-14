<script setup>
// Shown when a content fetch fails. Without it the views resolve from
// "Loading…" to an empty section, which reads as "there is nothing here"
// rather than "the API didn't answer".
defineProps({
  message: {
    type: String,
    default: "We couldn't load this content just now.",
  },
})
defineEmits(['retry'])
</script>

<template>
  <div class="load-error" role="alert">
    <p>{{ message }} Check your connection and try again.</p>
    <button type="button" class="btn btn--ghost" @click="$emit('retry')">
      Try again
    </button>
  </div>
</template>

<style scoped>
.load-error {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-4);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--space-5);
}
.load-error p { margin: 0; }
</style>
