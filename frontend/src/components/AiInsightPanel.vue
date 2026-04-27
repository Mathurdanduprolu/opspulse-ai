<script setup>
import { computed } from 'vue'
import MarkdownIt from 'markdown-it'

import LoadingState from './LoadingState.vue'

const props = defineProps({
  insights: {
    type: Array,
    default: () => [],
  },
  analysisMarkdown: {
    type: String,
    default: '',
  },
  analysisLoading: {
    type: Boolean,
    default: false,
  },
  analysisError: {
    type: String,
    default: '',
  },
})

const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
})

const renderedMarkdown = computed(() => md.render(props.analysisMarkdown || ''))

const severityClass = (severity) => {
  if (severity === 'CRITICAL') return 'border-red-400/30 bg-red-400/10 text-red-100'
  if (severity === 'HIGH') return 'border-orange-400/30 bg-orange-400/10 text-orange-100'
  if (severity === 'MEDIUM') return 'border-yellow-400/30 bg-yellow-400/10 text-yellow-100'
  return 'border-sky-400/30 bg-sky-400/10 text-sky-100'
}
</script>

<template>
  <div class="grid gap-6 xl:grid-cols-[1.1fr,1fr]">
    <div class="glass-panel p-6">
      <div class="flex items-center justify-between gap-4">
        <div>
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-sky-300">AI Insights</p>
          <h3 class="mt-3 font-display text-2xl font-semibold text-white">Top Operational Signals</h3>
        </div>
        <span class="rounded-full border border-sky-400/20 bg-sky-400/10 px-3 py-1 text-xs font-semibold uppercase tracking-[0.24em] text-sky-200">
          Top 3
        </span>
      </div>

      <div class="mt-6 space-y-4">
        <article
          v-for="insight in props.insights.slice(0, 3)"
          :key="insight.id"
          class="rounded-3xl border border-white/8 bg-white/[0.03] p-5"
        >
          <div class="flex flex-wrap items-center justify-between gap-3">
            <span class="status-pill text-[11px]" :class="severityClass(insight.severity)">
              {{ insight.severity }}
            </span>
            <span class="text-xs uppercase tracking-[0.24em] text-slate-400">
              Confidence {{ Math.round((insight.confidence || 0) * 100) }}%
            </span>
          </div>
          <h4 class="mt-4 font-display text-xl text-white">{{ insight.title }}</h4>
          <p class="mt-3 text-sm leading-7 text-slate-300">{{ insight.description }}</p>
          <p class="mt-4 text-sm leading-7 text-slate-400">
            <span class="font-semibold text-slate-200">Recommended action:</span>
            {{ insight.recommendation }}
          </p>
        </article>

        <p v-if="!props.insights.length" class="text-sm text-slate-400">
          No AI insights are available yet. Reset the demo data or run AI analysis.
        </p>
      </div>
    </div>

    <div class="glass-panel p-6">
      <div class="flex items-center justify-between gap-4">
        <div>
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-emerald-300">CrewAI Summary</p>
          <h3 class="mt-3 font-display text-2xl font-semibold text-white">Executive Narrative</h3>
        </div>
      </div>

      <LoadingState
        v-if="props.analysisLoading"
        class="py-12"
        label="Running multi-agent warehouse analysis..."
      />

      <p v-else-if="props.analysisError" class="mt-6 rounded-2xl border border-red-400/20 bg-red-400/10 p-4 text-sm text-red-200">
        {{ props.analysisError }}
      </p>

      <div
        v-else
        class="markdown-body mt-6 rounded-3xl border border-white/8 bg-slate-950/35 p-5"
        v-html="renderedMarkdown"
      ></div>
    </div>
  </div>
</template>

