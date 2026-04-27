<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: {
    type: String,
    required: true,
  },
  value: {
    type: [String, Number],
    required: true,
  },
  subtitle: {
    type: String,
    default: '',
  },
  status: {
    type: String,
    default: 'neutral',
  },
  icon: {
    type: String,
    default: 'OPS',
  },
})

const statusClass = computed(() => {
  const status = props.status.toLowerCase()
  if (status === 'good') return 'from-emerald-400/25 to-emerald-500/5 border-emerald-400/20 text-emerald-200'
  if (status === 'warning') return 'from-yellow-400/20 to-yellow-500/5 border-yellow-400/20 text-yellow-100'
  if (status === 'danger') return 'from-red-400/20 to-red-500/5 border-red-400/20 text-red-100'
  return 'from-sky-400/20 to-sky-500/5 border-sky-400/20 text-sky-100'
})
</script>

<template>
  <div class="glass-panel bg-gradient-to-br p-5" :class="statusClass">
    <div class="flex items-start justify-between gap-4">
      <div>
        <p class="text-xs font-semibold uppercase tracking-[0.24em] text-slate-300">{{ title }}</p>
        <p class="mt-4 font-display text-3xl font-semibold text-white">{{ value }}</p>
        <p class="mt-2 text-sm text-slate-300">{{ subtitle }}</p>
      </div>
      <div class="rounded-2xl border border-white/10 bg-white/10 px-3 py-2 font-display text-sm font-semibold tracking-[0.24em] text-white/90">
        {{ icon }}
      </div>
    </div>
  </div>
</template>

