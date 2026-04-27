<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

import { warehouseApi } from './api/warehouseApi'
import HeaderBar from './components/HeaderBar.vue'
import LoadingState from './components/LoadingState.vue'
import Sidebar from './components/Sidebar.vue'
import AiCommandCenterPage from './pages/AiCommandCenterPage.vue'
import DashboardPage from './pages/DashboardPage.vue'
import RiskBoardPage from './pages/RiskBoardPage.vue'
import WarehouseFlowPage from './pages/WarehouseFlowPage.vue'

const currentPage = ref('dashboard')
const summary = ref(null)
const loadingSummary = ref(true)
const summaryError = ref('')
let refreshHandle

const pages = {
  dashboard: DashboardPage,
  risks: RiskBoardPage,
  command: AiCommandCenterPage,
  flow: WarehouseFlowPage,
}

const currentView = computed(() => pages[currentPage.value] || DashboardPage)

const fetchSummary = async () => {
  loadingSummary.value = true
  summaryError.value = ''

  try {
    summary.value = await warehouseApi.getDashboardSummary()
  } catch (error) {
    summaryError.value = error.message
  } finally {
    loadingSummary.value = false
  }
}

const setPage = (pageKey) => {
  currentPage.value = pageKey
}

onMounted(async () => {
  await fetchSummary()
  refreshHandle = window.setInterval(fetchSummary, 60000)
})

onBeforeUnmount(() => {
  if (refreshHandle) {
    window.clearInterval(refreshHandle)
  }
})
</script>

<template>
  <div class="min-h-screen">
    <div class="flex min-h-screen flex-col lg:flex-row">
      <Sidebar :current-page="currentPage" @navigate="setPage" />

      <div class="flex min-h-screen flex-1 flex-col">
        <HeaderBar
          :current-page="currentPage"
          :summary="summary"
          :loading="loadingSummary"
          :error="summaryError"
          @refresh="fetchSummary"
        />

        <main class="flex-1 px-4 pb-6 pt-2 sm:px-6 lg:px-8">
          <LoadingState
            v-if="loadingSummary && !summary"
            label="Loading control tower snapshot..."
            class="mt-12"
          />

          <component
            :is="currentView"
            v-else
            :summary="summary"
            @refresh-summary="fetchSummary"
          />
        </main>
      </div>
    </div>
  </div>
</template>
