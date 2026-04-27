<script setup>
import { ref } from 'vue'
import MarkdownIt from 'markdown-it'

import { warehouseApi } from '../api/warehouseApi'

const props = defineProps({
  samplePrompts: {
    type: Array,
    default: () => [],
  },
})

const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
})

const input = ref('')
const loading = ref(false)
const error = ref('')
const messages = ref([
  {
    role: 'assistant',
    content:
      'Ask about warehouse delays, labor balance, low stock, root causes, or supervisor actions. I will answer from the current mock warehouse context.',
  },
])

const renderMarkdown = (content) => md.render(content || '')

const sendMessage = async (prompt = input.value) => {
  const question = prompt.trim()
  if (!question || loading.value) return

  error.value = ''
  messages.value.push({ role: 'user', content: question })
  input.value = ''
  loading.value = true

  try {
    const result = await warehouseApi.askControlTower(question)
    messages.value.push({
      role: 'assistant',
      content: result.answer,
      supportingData: result.supporting_data,
    })
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="glass-panel p-6">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <p class="text-xs font-semibold uppercase tracking-[0.28em] text-sky-300">Chat With OpsPulse AI</p>
        <h2 class="mt-3 font-display text-2xl font-semibold text-white">Control Tower Conversation</h2>
      </div>
      <p class="max-w-md text-sm leading-7 text-slate-400">
        Answers are grounded in the current SQLite warehouse snapshot. If OpenAI is not configured, the app will tell you exactly what is missing.
      </p>
    </div>

    <div class="mt-6 flex flex-wrap gap-3">
      <button
        v-for="prompt in props.samplePrompts"
        :key="prompt"
        type="button"
        class="rounded-full border border-sky-400/20 bg-sky-400/8 px-4 py-2 text-sm text-sky-100 transition hover:bg-sky-400/18"
        @click="sendMessage(prompt)"
      >
        {{ prompt }}
      </button>
    </div>

    <div class="mt-6 space-y-4 rounded-3xl border border-white/8 bg-slate-950/35 p-4">
      <div
        v-for="(message, index) in messages"
        :key="`${message.role}-${index}`"
        class="flex"
        :class="message.role === 'user' ? 'justify-end' : 'justify-start'"
      >
        <div
          class="max-w-3xl rounded-3xl px-5 py-4"
          :class="
            message.role === 'user'
              ? 'bg-sky-500/20 text-slate-50'
              : 'border border-white/8 bg-white/[0.04] text-slate-200'
          "
        >
          <div class="markdown-body" v-html="renderMarkdown(message.content)"></div>

          <div
            v-if="message.supportingData"
            class="mt-4 rounded-2xl border border-white/8 bg-slate-900/40 p-4 text-xs text-slate-400"
          >
            <p class="font-semibold uppercase tracking-[0.24em] text-slate-300">Supporting Context</p>
            <p class="mt-2">
              Health score:
              {{ message.supportingData.executive_kpis?.warehouse_health_score ?? 'N/A' }}
              |
              Shipment risks:
              {{ message.supportingData.executive_kpis?.shipment_risk_count ?? 'N/A' }}
              |
              Inbound backlog:
              {{ message.supportingData.executive_kpis?.inbound_backlog ?? 'N/A' }}
            </p>
          </div>
        </div>
      </div>

      <div v-if="loading" class="flex justify-start">
        <div class="rounded-3xl border border-sky-400/20 bg-sky-400/10 px-5 py-4 text-sm text-sky-100">
          Thinking through the warehouse data...
        </div>
      </div>
    </div>

    <p v-if="error" class="mt-4 rounded-2xl border border-red-400/20 bg-red-400/10 p-4 text-sm text-red-200">
      {{ error }}
    </p>

    <div class="mt-6 flex flex-col gap-4 sm:flex-row">
      <textarea
        v-model="input"
        rows="3"
        class="min-h-[110px] flex-1 rounded-3xl border border-white/10 bg-slate-950/40 px-4 py-4 text-sm text-slate-100 outline-none transition placeholder:text-slate-500 focus:border-sky-400/30"
        placeholder="Why are shipments delayed today?"
        @keydown.enter.exact.prevent="sendMessage()"
      ></textarea>
      <button
        type="button"
        class="rounded-3xl border border-sky-400/30 bg-sky-400/12 px-6 py-4 text-sm font-semibold text-sky-100 transition hover:bg-sky-400/20 disabled:cursor-not-allowed disabled:opacity-60 sm:w-44"
        :disabled="loading"
        @click="sendMessage()"
      >
        {{ loading ? 'Sending...' : 'Send Question' }}
      </button>
    </div>
  </div>
</template>

