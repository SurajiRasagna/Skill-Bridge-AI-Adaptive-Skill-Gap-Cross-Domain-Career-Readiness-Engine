import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export function extractErrorMessage(err) {
  if (err?.response?.data?.detail) {
    const detail = err.response.data.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) {
      return detail.map((d) => d.msg || JSON.stringify(d)).join('; ')
    }
  }
  return err?.message || 'Unexpected network error while communicating with SkillBridge API.'
}

export const skillBridgeApi = {
  getHealth: async () => (await api.get('/health')).data,
  getPersonas: async () => (await api.get('/personas')).data,
  getRoles: async () => (await api.get('/roles')).data,
  ingestProfile: async (payload) => (await api.post('/profile/ingest', payload)).data,
  recalculateRoadmap: async (payload) => (await api.post('/roadmap/recalculate', payload)).data,
  getDiagnosticQuestion: async (payload) => (await api.post('/diagnostics/question', payload)).data,
  evaluateDiagnostic: async (payload) => (await api.post('/diagnostics/evaluate', payload)).data,
  comparePivots: async (payload) => (await api.post('/pivot/compare', payload)).data,
  exportPlan: async (payload) => (await api.post('/export/plan', payload)).data,
  screenResume: async (formData, options = {}) =>
    (
      await api.post('/resume/screen', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 120000,
        onUploadProgress: options.onUploadProgress,
        signal: options.signal,
      })
    ).data,
  // Backwards-compatible alias for the original image-only endpoint.
  optimizeResumeImage: async (formData, options = {}) =>
    (
      await api.post('/resume/optimize-image', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 120000,
        onUploadProgress: options.onUploadProgress,
        signal: options.signal,
      })
    ).data,
}

