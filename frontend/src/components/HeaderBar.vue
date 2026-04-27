<script setup>
import { computed } from 'vue'

const props = defineProps({
  currentPage: {
    type: String,
    default: 'dashboard',
  },
  summary: {
    type: Object,
    default: null,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  error: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['refresh'])

const pageLabels = {
  dashboard: 'Warehouse Overview',
  risks: 'Risk Board',
  command: 'AI Command Center',
  flow: 'Warehouse Flow',
}

const pageTitle = computed(() => pageLabels[props.currentPage] || 'Warehouse Overview')

const healthPillClass = computed(() => {
  const status = props.summary?.health_status || 'RED'
  if (status === 'GREEN') return 'border-emerald-400/30 bg-emerald-400/12 text-emerald-200'
  if (status === 'YELLOW') return 'border-yellow-400/30 bg-yellow-400/12 text-yellow-200'
  if (status === 'ORANGE') return 'border-orange-400/30 bg-orange-400/12 text-orange-200'
  return 'border-red-400/30 bg-red-400/12 text-red-200'
})

const lastUpdated = computed(() => {
  if (!props.summary?.last_updated) return 'Waiting for snapshot'
  return new Intl.DateTimeFormat('en-US', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(props.summary.last_updated))
})
</script>

<template>
  <header class="px-4 pt-4 sm:px-6 lg:px-8">
    <div class="glass-panel flex flex-col gap-4 px-5 py-5 lg:flex-row lg:items-center lg:justify-between">
      <div>
        <p class="text-sm uppercase tracking-[0.28em] text-sky-300/80">OpsPulse AI</p>
        <h1 class="mt-2 font-display text-2xl font-semibold text-slate-50 sm:text-3xl">{{ pageTitle }}</h1>
        <div class="mt-3 flex flex-wrap gap-3 text-sm text-slate-300">
          <span>Warehouse: {{ summary?.warehouse?.warehouse_code || 'WH-CHICAGO-01' }}</span>
          <span>Shift: Morning</span>
          <span>Last Updated: {{ lastUpdated }}</span>
        </div>
        <p v-if="error" class="mt-2 text-sm text-red-300">{{ error }}</p>
      </div>

      <div class="flex flex-col items-start gap-3 sm:flex-row sm:items-center">
        <div class="status-pill" :class="healthPillClass">
          <span class="h-2 w-2 rounded-full bg-current"></span>
          Health {{ summary?.health_status || 'RED' }}
        </div>
        <button
          type="button"
          class="rounded-2xl border border-sky-400/30 bg-sky-400/10 px-4 py-3 text-sm font-semibold text-sky-100 transition hover:bg-sky-400/20"
          :disabled="loading"
          @click="emit('refresh')"
        >
          {{ loading ? 'Refreshing...' : 'Refresh Snapshot' }}
        </button>
      </div>
    </div>
  </header>
</template>

