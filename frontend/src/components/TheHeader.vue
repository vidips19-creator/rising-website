<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

const menuOpen = ref(false)
const closeMenu = () => { menuOpen.value = false }

// Close the mobile menu on any navigation, including back/forward.
const route = useRoute()
watch(() => route.fullPath, closeMenu)
</script>

<template>
  <header class="nav" @keydown.esc="closeMenu">
    <div class="container nav__inner">
      <RouterLink to="/" class="brand" @click="closeMenu">
        <img src="/logo-mark.png" alt="" class="brand__logo" width="52" height="32" />
        <span class="brand__name">RisingCompute</span>
      </RouterLink>

      <button
        type="button"
        class="nav__toggle"
        :aria-expanded="menuOpen"
        aria-controls="site-nav"
        :aria-label="menuOpen ? 'Close menu' : 'Open menu'"
        @click="menuOpen = !menuOpen"
      >
        <span></span><span></span><span></span>
      </button>

      <nav id="site-nav" class="nav__links" :class="{ 'nav__links--open': menuOpen }" aria-label="Main">
        <RouterLink to="/products">Products</RouterLink>
        <RouterLink to="/technology">Technology</RouterLink>
        <RouterLink to="/about">About</RouterLink>
        <RouterLink to="/careers">Careers</RouterLink>
        <RouterLink to="/blog">Insights</RouterLink>
        <RouterLink to="/contact" class="btn btn--primary nav__cta">Talk to us</RouterLink>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: var(--nav-height);
  z-index: 50;
  background: var(--color-bg);
  border-bottom: 1px solid var(--color-border-soft);
}

.nav__inner {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-5);
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: var(--space-3);
  min-height: 44px;
  color: var(--color-text);
  font-weight: var(--weight-semibold);
  letter-spacing: -0.01em;
}
.brand:hover { color: var(--color-text); }
.brand__logo { height: 32px; width: auto; display: block; }
.brand__name { font-size: var(--text-md); }

.nav__links {
  display: flex;
  align-items: center;
  gap: var(--space-6);
}
.nav__links :where(a):not(.btn) {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--color-text-muted);
  font-size: var(--text-base);
  font-weight: var(--weight-medium);
  box-shadow: inset 0 -2px 0 transparent;
}
.nav__links :where(a):not(.btn):hover {
  color: var(--color-text);
}
.nav__links :where(a.router-link-active):not(.btn) {
  color: var(--color-text);
  box-shadow: inset 0 -2px 0 var(--color-accent);
}

.nav__toggle {
  display: none;
  flex-direction: column;
  justify-content: center;
  gap: 5px;
  width: 44px;
  height: 44px;
  padding: 0 var(--space-3);
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  cursor: pointer;
}
.nav__toggle span {
  display: block;
  width: 100%;
  height: 2px;
  background: var(--color-text);
  border-radius: 2px;
}

@media (max-width: 899.98px) {
  .nav__toggle { display: flex; }
  .nav__links {
    position: absolute;
    top: var(--nav-height);
    left: 0;
    right: 0;
    flex-direction: column;
    align-items: stretch;
    gap: 0;
    padding: var(--space-2) var(--space-5) var(--space-5);
    background: var(--color-bg);
    border-bottom: 1px solid var(--color-border);
    visibility: hidden;
    opacity: 0;
    transition: opacity var(--transition), visibility var(--transition);
  }
  .nav__links--open {
    visibility: visible;
    opacity: 1;
  }
  .nav__links :where(a):not(.btn) {
    min-height: 48px;
    border-bottom: 1px solid var(--color-border-soft);
    box-shadow: none;
  }
  .nav__links :where(a.router-link-active):not(.btn) {
    color: var(--color-accent);
    box-shadow: none;
  }
  .nav__cta { margin-top: var(--space-5); }
}
</style>
