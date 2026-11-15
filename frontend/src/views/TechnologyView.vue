<script setup>
import SectionHero from '@/components/SectionHero.vue'
import CtaBand from '@/components/CtaBand.vue'
import { useSeo } from '@/composables/useSeo'

useSeo(() => ({
  title: 'How handwoven RTL is made: RisingCompute',
  description: 'How we build onboard compute for space and robotics: hand-written RTL with a named author for every line, verification-first with UVM coverage, FPGA-to-ASIC portability, and security built into the architecture rather than bolted on.',
  canonical: '/technology',
}))

const pillars = [
  {
    title: 'Written by hand',
    body: 'Every line of RTL and flight code has an author who can explain it and a second engineer who reviewed it. We do not ship generated code, and we do not ship code nobody on the team understands.',
  },
  {
    title: 'Flown before it is sold',
    body: 'The blocks in the catalogue descend from code that has executed in orbit on five-plus flight packages and spacecraft. You inherit that record, not a promise.',
  },
  {
    title: 'Parallel by design',
    body: 'Datapaths are parallel from the first line of RTL. The architecture is not a serial CPU that we widened — it is parallel-native.',
  },
  {
    title: 'Verification-first',
    body: 'Every block ships with UVM testbenches, a coverage plan, and traceable test vectors. Heritage you can audit, not heritage you have to take on faith.',
  },
  {
    title: 'FPGA → ASIC portability',
    body: 'The same RTL synthesises on Xilinx UltraScale+, Intel Agilex, and standard 28nm / 40nm ASIC libraries. Prototype fast, ship slow, but with the same code.',
  },
  {
    title: 'Security as architecture',
    body: 'Constant-time datapaths, side-channel-aware routing, and a security white paper per release — not a checklist bolted on at integration time.',
  },
]
</script>

<template>
  <SectionHero
    title="How a handwoven block is made."
    subtitle="Six habits that show up in every block we ship. They are slower than generating the code, and they are the reason the code can be trusted. For the spec-sheet version, request a datasheet."
  />

  <!-- PILLARS -->
  <section class="section section--tight">
    <div class="container cols cols--2 pillars">
      <article v-for="p in pillars" :key="p.title">
        <h3>{{ p.title }}</h3>
        <p>{{ p.body }}</p>
      </article>
    </div>
  </section>

  <!-- DIAGRAM -->
  <section class="section section--tight section--ruled">
    <div class="container">
      <div class="section-head">
        <h2>The stack, at a glance.</h2>
        <p>Three product blocks. One shared verification toolchain. Same RTL from FPGA to ASIC.</p>
      </div>

      <div class="stack">
        <div class="layer layer--yours">
          <span class="layer__title">Customer SoC / FPGA</span>
          <span class="layer__sub">Your design</span>
        </div>
        <div class="stack__pipe" aria-hidden="true"></div>
        <div class="stack__row">
          <div class="layer">
            <span class="layer__title">AI Inference IP</span>
            <span class="layer__sub mono">INT8 / INT4</span>
          </div>
          <div class="layer">
            <span class="layer__title">Cybersecurity IP</span>
            <span class="layer__sub mono">AES, SHA, ECC</span>
          </div>
          <div class="layer">
            <span class="layer__title">Communication IP</span>
            <span class="layer__sub mono">SpaceWire, CAN, UART</span>
          </div>
        </div>
        <div class="stack__pipe" aria-hidden="true"></div>
        <div class="layer">
          <span class="layer__title">Verification and integration toolchain</span>
          <span class="layer__sub">UVM testbenches, reference designs, integration guides</span>
        </div>
      </div>
    </div>
  </section>

  <CtaBand
    title="Want the long version?"
    text="Request a technical brief or schedule a 30-minute architect call."
    label="Request the brief"
  />
</template>

<style scoped>
.pillars { row-gap: var(--space-7); }
.pillars p { max-width: 52ch; }

.stack {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  max-width: 880px;
}
.layer {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: var(--space-4) var(--space-5);
  text-align: center;
}
/* The customer's own design is the one thing in the stack we don't ship. */
.layer--yours {
  background: transparent;
  border-style: dashed;
}
.layer__title { display: block; font-weight: var(--weight-medium); font-size: var(--text-md); color: var(--color-text); }
.layer__sub { display: block; color: var(--color-text-dim); font-size: var(--text-sm); margin-top: var(--space-1); }
.stack__pipe {
  width: 1px;
  height: var(--space-5);
  background: var(--color-border);
  align-self: center;
}
.stack__row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-3);
}
@media (max-width: 767.98px) {
  .stack__row { grid-template-columns: 1fr; }
}
</style>
