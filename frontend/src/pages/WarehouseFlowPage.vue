<script setup>
import { computed, onMounted, ref } from 'vue'

import { warehouseApi } from '../api/warehouseApi'
import LoadingState from '../components/LoadingState.vue'
import WarehouseFlowView from '../components/WarehouseFlowView.vue'

const props = defineProps({
  summary: {
    type: Object,
    default: null,
  },
})

const loading = ref(true)
const error = ref('')
const inboundDelays = ref([])
const outboundAtRisk = ref([])
const inventoryHealth = ref({ low_stock: [], blocked_stock: [] })
const taskExceptions = ref({ failed_tasks: [], queue_exceptions: [] })

const resolveStatus = (value, thresholds) => {
  if (value >= thresholds.red) return 'RED'
  if (value >= thresholds.orange) return 'ORANGE'
  if (value >= thresholds.yellow) return 'YELLOW'
  return 'GREEN'
}

const loadFlowData = async () => {
  loading.value = true
  error.value = ''
  try {
    const [inboundResponse, outboundResponse, inventoryResponse, taskResponse] = await Promise.all([
      warehouseApi.getInboundDelays(),
      warehouseApi.getOutboundAtRisk(),
      warehouseApi.getInventoryHealth(),
      warehouseApi.getTaskExceptions(),
    ])
    inboundDelays.value = inboundResponse
    outboundAtRisk.value = outboundResponse
    inventoryHealth.value = inventoryResponse
    taskExceptions.value = taskResponse
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
}

const flowStages = computed(() => {
  const failedTasks = taskExceptions.value.failed_tasks || []
  const queueExceptions = taskExceptions.value.queue_exceptions || []
  const lowStock = inventoryHealth.value.low_stock || []
  const blockedStock = inventoryHealth.value.blocked_stock || []
  const kpis = props.summary?.latest_kpis || {}

  const inboundQueue = queueExceptions.filter((item) => item.process_area === 'INBOUND').length
  const shippingQueue = queueExceptions.filter((item) => item.process_area === 'SHIPPING').length
  const putawayFailures = failedTasks.filter((item) => item.task_type === 'PUTAWAY').length
  const pickFailures = failedTasks.filter((item) => item.task_type === 'PICK').length
  const packingPressure = outboundAtRisk.value.filter((item) => item.progress_percent < 60).length
  const dockDoorThreeDelays = inboundDelays.value.filter((item) => item.dock_door === 'Dock Door 3').length

  return [
    {
      name: 'Inbound',
      status: resolveStatus(inboundDelays.value.length, { yellow: 4, orange: 8, red: 12 }),
      kpiLabel: 'Delayed Deliveries',
      kpiValue: inboundDelays.value.length,
      riskCount: dockDoorThreeDelays,
      note: 'Inbound congestion is being driven by delayed unloads and slow handoff into receiving lanes.',
    },
    {
      name: 'Receiving',
      status: resolveStatus(inboundQueue, { yellow: 3, orange: 6, red: 9 }),
      kpiLabel: 'Inbound Queue Exceptions',
      kpiValue: inboundQueue,
      riskCount: queueExceptions.filter((item) => item.retry_count > 3 && item.process_area === 'INBOUND').length,
      note: 'Receiving stability depends on queue recovery and labor coverage at the dock.',
    },
    {
      name: 'Putaway',
      status: resolveStatus(putawayFailures, { yellow: 3, orange: 7, red: 11 }),
      kpiLabel: 'Failed Putaway Tasks',
      kpiValue: putawayFailures,
      riskCount: Math.max(putawayFailures, dockDoorThreeDelays),
      note: 'Putaway is stressed by congested destination bins and slow dock clearance.',
    },
    {
      name: 'Picking',
      status: resolveStatus(pickFailures + lowStock.length, { yellow: 7, orange: 13, red: 18 }),
      kpiLabel: 'Pick Failure Pressure',
      kpiValue: pickFailures,
      riskCount: lowStock.length + blockedStock.length,
      note: 'Zone A short picks and blocked fast-pick stock are the main outbound bottleneck.',
    },
    {
      name: 'Packing',
      status: resolveStatus(packingPressure, { yellow: 4, orange: 8, red: 12 }),
      kpiLabel: 'Orders Behind Pack Readiness',
      kpiValue: packingPressure,
      riskCount: outboundAtRisk.value.length,
      note: 'Packing is absorbing upstream variance from late picks and uneven order readiness.',
    },
    {
      name: 'Shipping',
      status: resolveStatus((kpis.shipment_risk_count || 0) + shippingQueue, { yellow: 10, orange: 18, red: 26 }),
      kpiLabel: 'Shipment Risk Count',
      kpiValue: kpis.shipment_risk_count || outboundAtRisk.value.length,
      riskCount: shippingQueue,
      note: 'Shipping is under pressure from carrier cutoff exposure and queue retry churn.',
    },
  ]
})

onMounted(loadFlowData)
</script>

<template>
  <section class="space-y-6 pt-4">
    <div v-if="loading" class="glass-panel py-16">
      <LoadingState label="Building warehouse flow map..." />
    </div>

    <div
      v-else-if="error"
      class="rounded-3xl border border-red-400/20 bg-red-400/10 p-6 text-sm text-red-200"
    >
      {{ error }}
    </div>

    <template v-else>
      <WarehouseFlowView :stages="flowStages" />

      <div class="grid gap-6 xl:grid-cols-3">
        <div class="glass-panel p-6">
          <p class="text-xs font-semibold uppercase tracking-[0.24em] text-red-300">Hotspot 1</p>
          <h3 class="mt-3 font-display text-xl text-white">Dock Door 3</h3>
          <p class="mt-4 text-sm leading-7 text-slate-300">
            {{ inboundDelays.filter((item) => item.dock_door === 'Dock Door 3').length }} delayed inbound deliveries are concentrated at Dock Door 3, extending dock-to-stock cycle time and starving downstream putaway.
          </p>
        </div>

        <div class="glass-panel p-6">
          <p class="text-xs font-semibold uppercase tracking-[0.24em] text-orange-300">Hotspot 2</p>
          <h3 class="mt-3 font-display text-xl text-white">Zone A Picking</h3>
          <p class="mt-4 text-sm leading-7 text-slate-300">
            {{ taskExceptions.failed_tasks.filter((item) => item.task_type === 'PICK').length }} failed pick tasks are still visible, with low-stock SKUs amplifying outbound short-pick exposure.
          </p>
        </div>

        <div class="glass-panel p-6">
          <p class="text-xs font-semibold uppercase tracking-[0.24em] text-yellow-300">Hotspot 3</p>
          <h3 class="mt-3 font-display text-xl text-white">Inventory Risk</h3>
          <p class="mt-4 text-sm leading-7 text-slate-300">
            {{ inventoryHealth.low_stock.length }} low-stock SKUs and {{ inventoryHealth.blocked_stock.length }} blocked-stock SKUs are adding friction to replenishment and pick completion.
          </p>
        </div>
      </div>
    </template>
  </section>
</template>
