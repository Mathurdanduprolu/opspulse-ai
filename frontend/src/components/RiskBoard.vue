<script setup>
const props = defineProps({
  risks: {
    type: Array,
    default: () => [],
  },
})

const severityClass = (severity) => {
  if (severity === 'CRITICAL') return 'border-red-400/30 bg-red-400/15 text-red-200'
  if (severity === 'HIGH') return 'border-orange-400/30 bg-orange-400/15 text-orange-200'
  if (severity === 'MEDIUM') return 'border-yellow-400/30 bg-yellow-400/15 text-yellow-200'
  return 'border-sky-400/30 bg-sky-400/15 text-sky-200'
}

const formatTimestamp = (value) => {
  if (!value) return 'N/A'
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  }).format(new Date(value))
}
</script>

<template>
  <div class="glass-panel overflow-hidden">
    <div class="overflow-x-auto">
      <table class="min-w-full divide-y divide-white/10 text-left">
        <thead class="bg-white/[0.03]">
          <tr class="text-xs uppercase tracking-[0.24em] text-slate-400">
            <th class="px-5 py-4">Severity</th>
            <th class="px-5 py-4">Area</th>
            <th class="px-5 py-4">Issue</th>
            <th class="px-5 py-4">Impact</th>
            <th class="px-5 py-4">Recommendation</th>
            <th class="px-5 py-4">Confidence</th>
            <th class="px-5 py-4">Status</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-white/6">
          <tr v-for="risk in props.risks" :key="risk.id" class="align-top">
            <td class="px-5 py-5">
              <div class="space-y-2">
                <span class="status-pill text-[11px]" :class="severityClass(risk.severity)">
                  {{ risk.severity }}
                </span>
                <p class="text-xs text-slate-500">{{ formatTimestamp(risk.created_at) }}</p>
              </div>
            </td>
            <td class="px-5 py-5 text-sm text-slate-300">{{ risk.area }}</td>
            <td class="px-5 py-5">
              <p class="font-medium text-slate-100">{{ risk.issue }}</p>
              <p class="mt-2 max-w-sm text-sm leading-6 text-slate-400">{{ risk.description }}</p>
            </td>
            <td class="px-5 py-5 max-w-sm text-sm leading-6 text-slate-300">{{ risk.impact }}</td>
            <td class="px-5 py-5 max-w-sm text-sm leading-6 text-slate-300">{{ risk.recommendation }}</td>
            <td class="px-5 py-5 text-sm font-semibold text-sky-200">{{ Math.round((risk.confidence || 0) * 100) }}%</td>
            <td class="px-5 py-5 text-sm text-slate-300">{{ risk.status }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

