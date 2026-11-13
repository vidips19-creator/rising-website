<script setup>
import { RouterLink } from 'vue-router'

// One row of the IP catalogue. The whole row is the link.
defineProps({
  product: { type: Object, required: true },
})
</script>

<template>
  <li>
    <RouterLink :to="`/products/${product.slug}`" class="product">
      <div class="product__id">
        <h3>{{ product.name }}</h3>
        <span class="meta">{{ product.category_label }}</span>
      </div>
      <div class="product__body">
        <p class="product__tagline">{{ product.tagline }}</p>
        <p>{{ product.summary }}</p>
      </div>
      <span class="product__more">View core</span>
    </RouterLink>
  </li>
</template>

<style scoped>
.product {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.7fr) auto;
  gap: var(--space-7);
  align-items: start;
  padding: var(--space-6) 0;
  color: var(--color-text);
}
.product__id h3 { margin: 0 0 var(--space-1); font-size: var(--text-xl); }
.product__body p { margin: 0; }
.product__body .product__tagline {
  color: var(--color-text);
  font-size: var(--text-md);
  margin-bottom: var(--space-2);
}
.product__more {
  color: var(--color-accent);
  font-weight: var(--weight-medium);
  line-height: 1.8;
  white-space: nowrap;
}
@media (hover: hover) {
  .product:hover .product__id h3 { color: var(--color-accent); }
  .product:hover .product__more { color: var(--color-accent-hover); }
}
@media (max-width: 899.98px) {
  .product { grid-template-columns: 1fr; gap: var(--space-3); padding: var(--space-5) 0; }
}
</style>
