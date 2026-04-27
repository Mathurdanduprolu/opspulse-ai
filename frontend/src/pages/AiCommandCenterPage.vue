<script setup>
import ControlTowerChat from '../components/ControlTowerChat.vue'

const samplePrompts = [
  'Why are shipments delayed today?',
  'Which zone is causing the most delay?',
  'What should the supervisor do next?',
  'Summarize warehouse health for leadership.',
  'Which SKUs need replenishment?',
]
</script>

<template>
  <section class="space-y-6 pt-4">
    <div class="glass-panel overflow-hidden p-6">
      <div class="grid gap-6 lg:grid-cols-[1.1fr,0.9fr]">
        <div>
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-sky-300">AI Command Center</p>
          <h2 class="mt-3 font-display text-3xl font-semibold text-white">Ask the Warehouse What It Needs</h2>
          <p class="mt-4 max-w-2xl text-sm leading-8 text-slate-300">
            This command-center chat uses the current mock warehouse context to answer operational questions about delays, root causes, risk concentration, low stock, and supervisor actions.
          </p>
        </div>
        <div class="rounded-3xl border border-white/8 bg-slate-950/35 p-5">
          <p class="text-xs font-semibold uppercase tracking-[0.24em] text-emerald-300">Suggested prompts</p>
          <div class="mt-4 space-y-3">
            <div
              v-for="prompt in samplePrompts"
              :key="prompt"
              class="rounded-2xl border border-white/8 bg-white/[0.03] px-4 py-3 text-sm text-slate-300"
            >
              {{ prompt }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <ControlTowerChat :sample-prompts="samplePrompts" />
  </section>
</template>

