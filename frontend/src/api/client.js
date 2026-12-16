import axios from 'axios'
import { API_BASE_URL } from '../lib/apiUrl.js'

const api = axios.create({
  baseURL: API_BASE_URL,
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
  // Multi-user profile management
  listUsers: async () => (await api.get('/users')).data,
  getUser: async (userId) => (await api.get(`/users/${encodeURIComponent(userId)}`)).data,
  createUser: async (payload) => (await api.post('/users', payload)).data,
  updateUser: async (userId, payload) =>
    (await api.put(`/users/${encodeURIComponent(userId)}`, payload)).data,
  deleteUser: async (userId) => (await api.delete(`/users/${encodeURIComponent(userId)}`)).data,
  switchUser: async (userId) =>
    (await api.post(`/users/${encodeURIComponent(userId)}/switch`)).data,
  updateUserWorkspace: async (userId, workspace) =>
    (await api.put(`/users/${encodeURIComponent(userId)}/workspace`, { workspace })).data,
  listUserResumes: async (userId) =>
    (await api.get(`/users/${encodeURIComponent(userId)}/resumes`)).data,
  deleteUserResume: async (userId, resumeId) =>
    (await api.delete(`/users/${encodeURIComponent(userId)}/resumes/${encodeURIComponent(resumeId)}`))
      .data,
  deleteAllUserResumes: async (userId) =>
    (await api.delete(`/users/${encodeURIComponent(userId)}/resume`)).data,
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

