import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 20000,
})

const unwrapError = (error) => {
  const message =
    error?.response?.data?.detail ||
    error?.response?.data?.message ||
    error?.message ||
    'Unable to reach the OpsPulse AI backend.'
  throw new Error(message)
}

export const warehouseApi = {
  async getDashboardSummary() {
    try {
      const { data } = await api.get('/api/dashboard/summary')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async getDashboardKpis() {
    try {
      const { data } = await api.get('/api/dashboard/kpis')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async getDashboardCharts() {
    try {
      const { data } = await api.get('/api/dashboard/charts')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async getRisks() {
    try {
      const { data } = await api.get('/api/risks')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async getInboundDelays() {
    try {
      const { data } = await api.get('/api/inbound/delays')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async getOutboundAtRisk() {
    try {
      const { data } = await api.get('/api/outbound/at-risk')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async getInventoryHealth() {
    try {
      const { data } = await api.get('/api/inventory/health')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async getLaborProductivity() {
    try {
      const { data } = await api.get('/api/labor/productivity')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async getTaskExceptions() {
    try {
      const { data } = await api.get('/api/tasks/exceptions')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async analyzeWarehouse() {
    try {
      const { data } = await api.post('/api/ai/analyze-warehouse')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async askControlTower(question) {
    try {
      const { data } = await api.post('/api/ai/ask-control-tower', { question })
      return data
    } catch (error) {
      unwrapError(error)
    }
  },

  async resetDemo() {
    try {
      const { data } = await api.post('/api/demo/reset')
      return data
    } catch (error) {
      unwrapError(error)
    }
  },
}

