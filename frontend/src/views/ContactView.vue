<script setup>
import { useRoute } from 'vue-router'
import SectionHero from '@/components/SectionHero.vue'
import ContactForm from '@/components/ContactForm.vue'
import { useSeo } from '@/composables/useSeo'

const route = useRoute()
// Must stay in step with ContactSubmission.INTEREST_CHOICES on the backend.
// An unrecognised ?interest= would otherwise preselect nothing and come back
// as a 400 the form has no field-level error slot to show.
const INTERESTS = [
  'ai-ip', 'security-ip', 'comms-ip', 'custom-asic', 'careers', 'press', 'other',
]
const requested = String(route.query.interest || '')
const defaultInterest = INTERESTS.includes(requested) ? requested : 'other'

useSeo(() => ({
  title: 'Request an IP core evaluation or datasheet — RisingCompute',
  description: 'Start an evaluation of our hand-written AI inference, cryptography, or communication IP cores. Conversations land with an engineer who has shipped flight code, not a sales rep. One business-day reply.',
  canonical: '/contact',
}))
</script>

<template>
  <SectionHero
    title="Start an evaluation."
    subtitle="Your message lands with an engineer who has shipped flight code, not a sales rep. One business-day reply."
  />

  <section class="section section--tight">
    <div class="container contact-grid">
      <div>
        <ContactForm :default-interest="defaultInterest" />
      </div>

      <div class="contact-info">
        <h2>Direct lines</h2>
        <dl class="ruled lines">
          <div>
            <dt>Email</dt>
            <dd><a href="mailto:contact@risingcompute.in">contact@risingcompute.in</a></dd>
          </div>
          <div>
            <dt>HQ</dt>
            <dd>Surat, Gujarat, India</dd>
          </div>
          <div>
            <dt>Incubation</dt>
            <dd>Awaiting incubation at STIIC, IIST, Thiruvananthapuram</dd>
          </div>
          <div>
            <dt>Hours</dt>
            <dd>Mon–Fri, 09:30–18:30 IST</dd>
          </div>
        </dl>

        <h2>What happens next</h2>
        <ol class="steps">
          <li>A short reply from a founder within one business day.</li>
          <li>A 30-minute qualification call.</li>
          <li>Datasheet and reference design under NDA.</li>
          <li>Evaluation licence terms.</li>
        </ol>
      </div>
    </div>
  </section>
</template>

<style scoped>
.contact-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr);
  gap: var(--space-8);
  align-items: start;
}
@media (max-width: 899.98px) { .contact-grid { grid-template-columns: 1fr; gap: var(--space-7); } }

.contact-info h2 { font-size: var(--text-xl); margin-bottom: var(--space-4); }
.lines { margin: 0 0 var(--space-7); }
.lines > div {
  display: grid;
  grid-template-columns: 104px 1fr;
  gap: var(--space-4);
  align-items: baseline;
  padding: var(--space-3) 0;
}
.lines dt { color: var(--color-text-dim); }
.lines dd a { display: inline-flex; align-items: center; min-height: 44px; margin: -10px 0; }
.lines dd { margin: 0; color: var(--color-text); overflow-wrap: anywhere; }

.steps {
  margin: 0;
  padding-left: var(--space-5);
  display: grid;
  gap: var(--space-2);
  color: var(--color-text-muted);
}
.steps li::marker { color: var(--color-text-dim); font-family: var(--font-mono); }
</style>
