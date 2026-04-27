<script setup>
import { onMounted, ref } from 'vue'

import { warehouseApi } from '../api/warehouseApi'
import LoadingState from '../components/LoadingState.vue'
import RiskBoard from '../components/RiskBoard.vue'

const risks = ref([])
const loading = ref(true)
const error = ref('')

const loadRisks = async () => {
  loading.value = true
  error.value = ''
  try {
    risks.value = await warehouseApi.getRisks()
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
}

onMounted(loadRisks)
</script>

<template>
  <section class="space-y-6 pt-4">
    <div class="glass-panel p-6">
      <div class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-sky-300">Risk Board</p>
          <h2 class="mt-3 font-display text-2xl font-semibold text-white">Operational Issues Needing Attention</h2>
        </div>
        <div class="rounded-2xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-slate-300">
          {{ risks.length }} active seeded insights
        </div>
      </div>
    </div>

    <div v-if="loading" class="glass-panel py-16">
      <LoadingState label="Loading risk board..." />
    </div>

    <div
      v-else-if="error"
      class="rounded-3xl border border-red-400/20 bg-red-400/10 p-6 text-sm text-red-200"
    >
      {{ error }}
    </div>

    <RiskBoard v-else :risks="risks" />
  </section>
</template>

