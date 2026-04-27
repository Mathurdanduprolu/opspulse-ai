<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import Chart from 'chart.js/auto'

const props = defineProps({
  title: {
    type: String,
    required: true,
  },
  subtitle: {
    type: String,
    default: '',
  },
  type: {
    type: String,
    default: 'bar',
  },
  data: {
    type: Object,
    default: () => ({ labels: [], datasets: [] }),
  },
  options: {
    type: Object,
    default: () => ({}),
  },
})

const canvasRef = ref(null)
let chartInstance

const renderChart = async () => {
  await nextTick()
  if (!canvasRef.value) return

  if (chartInstance) {
    chartInstance.destroy()
  }

  chartInstance = new Chart(canvasRef.value, {
    type: props.type,
    data: props.data,
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: {
            color: '#cbd5e1',
          },
        },
      },
      scales:
        props.type === 'doughnut'
          ? {}
          : {
              x: {
                ticks: { color: '#94a3b8' },
                grid: { color: 'rgba(148, 163, 184, 0.08)' },
              },
              y: {
                ticks: { color: '#94a3b8' },
                grid: { color: 'rgba(148, 163, 184, 0.08)' },
              },
            },
      ...props.options,
    },
  })
}

onMounted(renderChart)
watch(() => props.data, renderChart, { deep: true })
watch(() => props.type, renderChart)

onBeforeUnmount(() => {
  if (chartInstance) {
    chartInstance.destroy()
  }
})
</script>

<template>
  <div class="glass-panel p-5">
    <div class="mb-5">
      <p class="panel-title">{{ title }}</p>
      <p v-if="subtitle" class="mt-2 text-sm text-slate-400">{{ subtitle }}</p>
    </div>
    <div class="h-80">
      <canvas ref="canvasRef"></canvas>
    </div>
  </div>
</template>

