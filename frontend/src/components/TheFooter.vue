<script setup>
import { ref } from 'vue'
import { api } from '@/api/client'

const email = ref('')
const status = ref('idle') // idle | loading | success | error
const message = ref('')

async function subscribe() {
  if (!email.value) return
  status.value = 'loading'
  try {
    await api.subscribeNewsletter(email.value, 'footer')
    status.value = 'success'
    message.value = "You're on the list."
    email.value = ''
  } catch (err) {
    status.value = 'error'
    message.value = "We couldn't subscribe you. Try again in a moment."
  }
}

const year = new Date().getFullYear()
</script>

<template>
  <footer class="footer">
    <div class="selvedge" aria-hidden="true"></div>
    <div class="container footer__grid">
      <div class="footer__brand">
        <div class="brand-line">
          <img src="/logo-mark.png" alt="" class="brand-line__logo" width="46" height="28" />
          <strong>RisingCompute</strong>
        </div>
        <p>Handwoven RTL and flight software for hardware that has to work the first time.</p>
        <p class="meta">Awaiting incubation at STIIC, IIST.</p>
      </div>

      <nav aria-label="Company">
        <h2>Company</h2>
        <ul>
          <li><RouterLink to="/about">About</RouterLink></li>
          <li><RouterLink to="/careers">Careers</RouterLink></li>
          <li><RouterLink to="/blog">Insights</RouterLink></li>
          <li><RouterLink to="/contact">Contact</RouterLink></li>
        </ul>
      </nav>

      <nav aria-label="Products">
        <h2>Products</h2>
        <ul>
          <li><RouterLink to="/products/ai-inference-ip">AI Inference IP</RouterLink></li>
          <li><RouterLink to="/products/cybersecurity-ip">Cybersecurity IP</RouterLink></li>
          <li><RouterLink to="/products/communication-ip">Communication IP</RouterLink></li>
          <li><RouterLink to="/technology">Technology</RouterLink></li>
        </ul>
      </nav>

      <div class="footer__news">
        <h2>Newsletter</h2>
        <p class="meta">Quarterly technical updates. No spam.</p>
        <form class="footer__sub" @submit.prevent="subscribe">
          <input
            v-model="email"
            type="email"
            required
            placeholder="you@company.com"
            aria-label="Email address"
            autocomplete="email"
          />
          <button type="submit" class="btn btn--primary" :disabled="status === 'loading'">
            {{ status === 'loading' ? 'Subscribing…' : 'Subscribe' }}
          </button>
        </form>
        <p v-if="status === 'success'" class="footer__msg footer__msg--ok" role="status">{{ message }}</p>
        <p v-if="status === 'error'" class="footer__msg footer__msg--err" role="alert">{{ message }}</p>
      </div>
    </div>

    <div class="container">
      <div class="footer__bottom">
      <p>© {{ year }} RisingCompute Pvt Ltd. Handwoven in Surat, Gujarat, India.</p>
      <p class="footer__legal">
        <RouterLink to="/contact">Privacy</RouterLink>
        <RouterLink to="/contact">Terms</RouterLink>
        <a href="mailto:contact@risingcompute.in">contact@risingcompute.in</a>
      </p>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  padding: 0 0 var(--space-5);
}
.footer > .selvedge { margin-bottom: var(--space-8); }

.footer__grid {
  display: grid;
  grid-template-columns: 1.6fr 1fr 1fr 1.6fr;
  gap: var(--space-7);
  margin-bottom: var(--space-7);
}
@media (max-width: 899.98px) {
  .footer__grid { grid-template-columns: 1fr 1fr; gap: var(--space-6); }
  .footer__brand, .footer__news { grid-column: 1 / -1; }
}

.brand-line {
  display: inline-flex;
  align-items: center;
  gap: var(--space-3);
  margin-bottom: var(--space-3);
  color: var(--color-text);
  font-size: var(--text-md);
}
.brand-line__logo { height: 28px; width: auto; display: block; }
.footer__brand p { max-width: 32ch; margin-bottom: var(--space-2); }

.footer h2 {
  font-family: var(--font-sans);
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  letter-spacing: 0;
  color: var(--color-text-dim);
  margin-bottom: var(--space-2);
}
.footer ul {
  list-style: none;
  padding: 0;
  margin: 0;
}
.footer ul a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--color-text-muted);
}
.footer ul a:hover { color: var(--color-accent); }

.footer__news .meta { margin-bottom: var(--space-3); }
.footer__sub {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}
.footer__sub input {
  flex: 1 1 180px;
  min-width: 0;
  min-height: 44px;
  background: var(--color-bg-soft);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 0 var(--space-4);
  font-family: var(--font-sans);
  color: var(--color-text);
  font-size: var(--text-base);
}
.footer__sub input::placeholder { color: var(--color-text-dim); }
.footer__sub input:focus {
  outline: none;
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px var(--color-accent-soft);
}
.footer__msg { font-size: var(--text-sm); margin: var(--space-2) 0 0; }
.footer__msg--ok { color: var(--color-success); }
.footer__msg--err { color: var(--color-error); }

.footer__bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2) var(--space-5);
  padding-top: var(--space-4);
  border-top: 1px solid var(--color-border-soft);
  font-size: var(--text-sm);
}
.footer__bottom p { margin: 0; color: var(--color-text-dim); max-width: none; }
.footer__legal { display: flex; flex-wrap: wrap; gap: 0 var(--space-5); }
.footer__legal a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--color-text-muted);
}
.footer__legal a:hover { color: var(--color-accent); }
</style>
