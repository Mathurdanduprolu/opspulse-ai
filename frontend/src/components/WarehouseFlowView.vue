<script setup>
const props = defineProps({
  stages: {
    type: Array,
    default: () => [],
  },
})

const cardClass = (status) => {
  if (status === 'GREEN') return 'border-emerald-400/25 bg-emerald-400/10'
  if (status === 'YELLOW') return 'border-yellow-400/25 bg-yellow-400/10'
  if (status === 'ORANGE') return 'border-orange-400/25 bg-orange-400/10'
  return 'border-red-400/25 bg-red-400/10'
}

const badgeClass = (status) => {
  if (status === 'GREEN') return 'border-emerald-400/30 bg-emerald-400/15 text-emerald-200'
  if (status === 'YELLOW') return 'border-yellow-400/30 bg-yellow-400/15 text-yellow-200'
  if (status === 'ORANGE') return 'border-orange-400/30 bg-orange-400/15 text-orange-200'
  return 'border-red-400/30 bg-red-400/15 text-red-200'
}
</script>

<template>
  <div class="glass-panel overflow-hidden p-6">
    <div class="flex items-center justify-between gap-4">
      <div>
        <p class="text-xs font-semibold uppercase tracking-[0.28em] text-sky-300">Warehouse Flow</p>
        <h2 class="mt-3 font-display text-2xl font-semibold text-white">Inbound to Shipping Command View</h2>
      </div>
      <div class="hidden rounded-full border border-sky-400/20 bg-sky-400/10 px-4 py-2 text-xs font-semibold uppercase tracking-[0.24em] text-sky-200 sm:block">
        Demo Pipeline
      </div>
    </div>

    <div class="mt-8 grid gap-5 xl:grid-cols-6">
      <div
        v-for="(stage, index) in props.stages"
        :key="stage.name"
        class="relative rounded-3xl border p-5 shadow-status"
        :class="cardClass(stage.status)"
      >
        <div
          v-if="index < props.stages.length - 1"
          class="absolute right-[-18px] top-1/2 hidden h-[2px] w-8 -translate-y-1/2 bg-gradient-to-r from-sky-400/70 to-transparent xl:block"
        ></div>

        <div class="flex items-center justify-between gap-3">
          <p class="font-display text-xl font-semibold text-white">{{ stage.name }}</p>
          <span class="status-pill text-[11px]" :class="badgeClass(stage.status)">
            {{ stage.status }}
          </span>
        </div>

        <div class="mt-5">
          <p class="text-xs uppercase tracking-[0.24em] text-slate-400">{{ stage.kpiLabel }}</p>
          <p class="mt-2 font-display text-4xl font-semibold text-white">{{ stage.kpiValue }}</p>
        </div>

        <div class="mt-5 flex items-center justify-between rounded-2xl border border-white/8 bg-slate-950/30 px-4 py-3">
          <span class="text-xs uppercase tracking-[0.24em] text-slate-400">Risk Count</span>
          <span class="font-display text-lg text-slate-100">{{ stage.riskCount }}</span>
        </div>

        <p class="mt-5 text-sm leading-7 text-slate-300">{{ stage.note }}</p>
      </div>
    </div>
  </div>
</template>

