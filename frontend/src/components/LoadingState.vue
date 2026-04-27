<script setup>
defineProps({
  label: {
    type: String,
    default: 'Loading...',
  },
})
</script>

<template>
  <div class="flex flex-col items-center justify-center gap-4 text-center">
    <div class="h-12 w-12 animate-spin rounded-full border-4 border-sky-400/20 border-t-sky-300"></div>
    <p class="text-sm text-slate-400">{{ label }}</p>
  </div>
</template>

