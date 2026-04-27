<script setup>
import { computed, onMounted, ref } from 'vue'

import { warehouseApi } from '../api/warehouseApi'
import AiInsightPanel from '../components/AiInsightPanel.vue'
import ChartCard from '../components/ChartCard.vue'
import KpiCard from '../components/KpiCard.vue'
import LoadingState from '../components/LoadingState.vue'
import WarehouseHealthScore from '../components/WarehouseHealthScore.vue'

const props = defineProps({
  summary: {
    type: Object,
    default: null,
  },
})

const emit = defineEmits(['refresh-summary'])

const kpis = ref(null)
const charts = ref(null)
const risks = ref([])
const loading = ref(true)
const error = ref('')
const analysisLoading = ref(false)
const analysisError = ref('')
const analysisMarkdown = ref(
  '# Warehouse Control Tower AI Summary\n\n## Overall Health\nClick **Run AI Warehouse Analysis** to generate a fresh executive summary from the current warehouse snapshot.'
)

const getStatus = (value, thresholds) => {
  if (value >= thresholds.danger) return 'danger'
  if (value >= thresholds.warning) return 'warning'
  return 'good'
}

const formatPercent = (value) => `${Math.round(value)}%`

const cardData = computed(() => {
  if (!kpis.value) return []

  return [
    {
      title: 'Orders at Risk',
      value: kpis.value.shipment_risk_count,
      subtitle: 'Outbound orders flagged before carrier handoff',
      status: getStatus(kpis.value.shipment_risk_count, { warning: 10, danger: 20 }),
      icon: 'RSK',
    },
    {
      title: 'Open Warehouse Tasks',
      value: kpis.value.open_tasks,
      subtitle: 'Open or in-process execution tasks',
      status: getStatus(kpis.value.open_tasks, { warning: 110, danger: 150 }),
      icon: 'TSK',
    },
    {
      title: 'Failed Tasks',
      value: kpis.value.failed_tasks,
      subtitle: 'Tasks requiring recovery or supervisor review',
      status: getStatus(kpis.value.failed_tasks, { warning: 12, danger: 24 }),
      icon: 'FLR',
    },
    {
      title: 'Inbound Backlog',
      value: kpis.value.inbound_backlog,
      subtitle: 'Deliveries still in expected-to-putaway flow',
      status: getStatus(kpis.value.inbound_backlog, { warning: 10, danger: 16 }),
      icon: 'INB',
    },
    {
      title: 'Outbound Backlog',
      value: kpis.value.outbound_backlog,
      subtitle: 'Open outbound orders not yet shipped',
      status: getStatus(kpis.value.outbound_backlog, { warning: 28, danger: 38 }),
      icon: 'OUT',
    },
    {
      title: 'Labor Productivity',
      value: `${kpis.value.labor_productivity.toFixed(1)} tph`,
      subtitle: 'Tasks completed per active labor hour',
      status: kpis.value.labor_productivity < 75 ? 'warning' : 'good',
      icon: 'LAB',
    },
    {
      title: 'Dock-to-Stock Time',
      value: `${Math.round(kpis.value.dock_to_stock_avg_minutes)} min`,
      subtitle: 'Average minutes from receipt to putaway',
      status: kpis.value.dock_to_stock_avg_minutes > 120 ? 'danger' : 'good',
      icon: 'DTS',
    },
    {
      title: 'Inventory Accuracy',
      value: formatPercent(kpis.value.inventory_accuracy),
      subtitle: 'Snapshot inventory reliability signal',
      status: kpis.value.inventory_accuracy < 97 ? 'warning' : 'good',
      icon: 'INV',
    },
  ]
})

const loadDashboard = async () => {
  loading.value = true
  error.value = ''
  try {
    const [kpiResponse, chartResponse, riskResponse] = await Promise.all([
      warehouseApi.getDashboardKpis(),
      warehouseApi.getDashboardCharts(),
      warehouseApi.getRisks(),
    ])
    kpis.value = kpiResponse
    charts.value = chartResponse
    risks.value = riskResponse
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
}

const runAnalysis = async () => {
  analysisLoading.value = true
  analysisError.value = ''
  try {
    const result = await warehouseApi.analyzeWarehouse()
    analysisMarkdown.value = result.summary_markdown
    if (result.summary_markdown.includes('Warehouse context is not available')) {
      emit('refresh-summary')
    }
  } catch (requestError) {
    analysisError.value = requestError.message
  } finally {
    analysisLoading.value = false
  }
}

onMounted(loadDashboard)
</script>

<template>
  <section class="space-y-6 pt-4">
    <div v-if="loading" class="glass-panel py-16">
      <LoadingState label="Loading warehouse dashboard..." />
    </div>

    <div
      v-else-if="error"
      class="rounded-3xl border border-red-400/20 bg-red-400/10 p-6 text-sm text-red-200"
    >
      {{ error }}
    </div>

    <template v-else>
      <div class="grid gap-6 xl:grid-cols-[1.08fr,1.35fr]">
        <WarehouseHealthScore
          :score="props.summary?.health_score || kpis?.warehouse_health_score || 0"
          :status="props.summary?.health_status || kpis?.health_status || 'RED'"
        />

        <div class="glass-panel p-6">
          <div class="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p class="text-xs font-semibold uppercase tracking-[0.28em] text-sky-300">Supervisor Trigger</p>
              <h2 class="mt-3 font-display text-2xl font-semibold text-white">AI Warehouse Analysis</h2>
              <p class="mt-3 max-w-2xl text-sm leading-7 text-slate-300">
                Run the CrewAI workflow to turn today’s warehouse metrics, delays, inventory pressure, and labor imbalance into a leadership-ready summary.
              </p>
            </div>
            <button
              type="button"
              class="rounded-3xl border border-sky-400/30 bg-sky-400/12 px-6 py-4 text-sm font-semibold text-sky-100 transition hover:bg-sky-400/20 disabled:opacity-60"
              :disabled="analysisLoading"
              @click="runAnalysis"
            >
              {{ analysisLoading ? 'Running analysis...' : 'Run AI Warehouse Analysis' }}
            </button>
          </div>

          <div class="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div
              v-for="card in cardData.slice(0, 4)"
              :key="card.title"
              class="rounded-3xl border border-white/8 bg-slate-950/35 p-4"
            >
              <p class="text-xs uppercase tracking-[0.24em] text-slate-400">{{ card.title }}</p>
              <p class="mt-3 font-display text-3xl text-white">{{ card.value }}</p>
              <p class="mt-2 text-sm text-slate-400">{{ card.subtitle }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard
          v-for="card in cardData"
          :key="card.title"
          :title="card.title"
          :value="card.value"
          :subtitle="card.subtitle"
          :status="card.status"
          :icon="card.icon"
        />
      </div>

      <div class="grid gap-6 xl:grid-cols-2">
        <ChartCard
          title="Open Tasks by Type"
          subtitle="Execution load by warehouse work type"
          type="bar"
          :data="charts.open_tasks_by_type"
        />
        <ChartCard
          title="Orders at Risk by Hour"
          subtitle="When ship-request pressure is clustering"
          type="line"
          :data="charts.orders_at_risk_by_hour"
        />
        <ChartCard
          title="Dock-to-Stock Trend"
          subtitle="24-hour trend for inbound flow compression"
          type="line"
          :data="charts.dock_to_stock_trend"
        />
        <ChartCard
          title="Labor Productivity by Zone"
          subtitle="Tasks completed per active hour by zone"
          type="bar"
          :data="charts.labor_productivity_by_zone"
        />
        <ChartCard
          title="Failed Tasks by Process Area"
          subtitle="Where execution exceptions are landing"
          type="doughnut"
          :data="charts.failed_tasks_by_process_area"
        />
        <ChartCard
          title="Inventory Risk by SKU"
          subtitle="Low-stock and blocked-stock pressure"
          type="bar"
          :data="charts.inventory_risk_by_sku"
        />
      </div>

      <AiInsightPanel
        :insights="risks"
        :analysis-markdown="analysisMarkdown"
        :analysis-loading="analysisLoading"
        :analysis-error="analysisError"
      />
    </template>
  </section>
</template>
