<script setup>
const props = defineProps({
  currentPage: {
    type: String,
    default: 'dashboard',
  },
})

const emit = defineEmits(['navigate'])

const navItems = [
  { key: 'dashboard', label: 'Dashboard', hint: 'Live KPIs' },
  { key: 'risks', label: 'Risk Board', hint: 'AI signals' },
  { key: 'command', label: 'AI Command Center', hint: 'Ask questions' },
  { key: 'flow', label: 'Warehouse Flow', hint: 'Process view' },
]

const isActive = (key) => props.currentPage === key
</script>

<template>
  <aside class="border-b border-white/10 bg-slate-950/60 px-4 py-4 backdrop-blur-2xl lg:min-h-screen lg:w-80 lg:border-b-0 lg:border-r">
    <div class="mb-6 flex items-center justify-between lg:mb-10 lg:block">
      <div>
        <p class="font-display text-2xl font-semibold tracking-wide text-sky-300">OpsPulse AI</p>
        <p class="mt-1 text-sm text-slate-400">Warehouse Control Tower</p>
      </div>
      <div class="hidden rounded-full border border-sky-400/30 bg-sky-400/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.24em] text-sky-200 lg:inline-flex">
        Mission Control
      </div>
    </div>

    <nav class="flex gap-3 overflow-x-auto pb-1 lg:flex-col lg:overflow-visible">
      <button
        v-for="item in navItems"
        :key="item.key"
        type="button"
        class="group min-w-[170px] rounded-2xl border px-4 py-4 text-left transition duration-300 lg:min-w-0"
        :class="
          isActive(item.key)
            ? 'border-sky-400/40 bg-sky-400/12 shadow-status'
            : 'border-white/8 bg-white/[0.03] hover:border-sky-400/20 hover:bg-white/[0.06]'
        "
        @click="emit('navigate', item.key)"
      >
        <p
          class="font-display text-sm font-semibold uppercase tracking-[0.24em]"
          :class="isActive(item.key) ? 'text-sky-200' : 'text-slate-300'"
        >
          {{ item.label }}
        </p>
        <p class="mt-2 text-sm" :class="isActive(item.key) ? 'text-slate-200' : 'text-slate-400'">
          {{ item.hint }}
        </p>
      </button>
    </nav>

    <div class="mt-8 hidden rounded-3xl border border-emerald-400/20 bg-emerald-400/8 p-5 text-sm text-slate-300 lg:block">
      <p class="font-display text-sm font-semibold uppercase tracking-[0.24em] text-emerald-200">
        Supervisor Prompt
      </p>
      <p class="mt-3 leading-7">
        What is going wrong in the warehouse today, why is it happening, and what should we do next?
      </p>
    </div>
  </aside>
</template>

