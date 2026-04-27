<script setup>
import { computed } from 'vue'

const props = defineProps({
  score: {
    type: Number,
    default: 0,
  },
  status: {
    type: String,
    default: 'RED',
  },
})

const radius = 56
const circumference = 2 * Math.PI * radius

const normalizedScore = computed(() => Math.max(0, Math.min(100, props.score)))
const dashOffset = computed(() => circumference - (normalizedScore.value / 100) * circumference)

const strokeColor = computed(() => {
  if (props.status === 'GREEN') return '#22c55e'
  if (props.status === 'YELLOW') return '#facc15'
  if (props.status === 'ORANGE') return '#fb923c'
  return '#ef4444'
})

const statusClass = computed(() => {
  if (props.status === 'GREEN') return 'text-emerald-200'
  if (props.status === 'YELLOW') return 'text-yellow-200'
  if (props.status === 'ORANGE') return 'text-orange-200'
  return 'text-red-200'
})
</script>

<template>
  <div class="glass-panel h-full p-6">
    <div class="flex h-full flex-col justify-between gap-5">
      <div>
        <p class="text-xs font-semibold uppercase tracking-[0.3em] text-sky-300">Warehouse Health Score</p>
        <h2 class="mt-3 font-display text-2xl font-semibold text-white">Control Tower Readiness</h2>
      </div>

      <div class="flex flex-col items-center justify-center gap-5 lg:flex-row lg:justify-between">
        <div class="relative h-44 w-44">
          <svg class="h-44 w-44 -rotate-90" viewBox="0 0 140 140">
            <circle cx="70" cy="70" :r="radius" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="12" />
            <circle
              cx="70"
              cy="70"
              :r="radius"
              fill="none"
              :stroke="strokeColor"
              stroke-linecap="round"
              stroke-width="12"
              :stroke-dasharray="circumference"
              :stroke-dashoffset="dashOffset"
            />
          </svg>
          <div class="absolute inset-0 flex flex-col items-center justify-center">
            <p class="font-display text-5xl font-semibold text-white">{{ Math.round(normalizedScore) }}</p>
            <p class="mt-1 text-sm uppercase tracking-[0.28em] text-slate-400">/100</p>
          </div>
        </div>

        <div class="space-y-4 lg:max-w-xs">
          <p class="text-sm leading-7 text-slate-300">
            This score blends task failure, shipment risk, dock-to-stock delay, labor productivity, and inventory accuracy into one operational health signal.
          </p>
          <div class="status-pill" :class="statusClass">
            <span class="h-2 w-2 rounded-full" :style="{ backgroundColor: strokeColor }"></span>
            {{ status }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

