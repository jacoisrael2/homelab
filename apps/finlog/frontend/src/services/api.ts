import axios from 'axios'
import { useAuthStore } from '../store/authStore'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  timeout: 30000,
})

// Inject token on every request
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 globally
api.interceptors.response.use(
  (res) => res,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// ─── Auth ────────────────────────────────────────────────────────────────────
export const authAPI = {
  register: (data: { email: string; password: string; full_name: string }) =>
    api.post('/auth/register', data),
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
}

// ─── Transactions ─────────────────────────────────────────────────────────────
export const transactionsAPI = {
  list: (params?: Record<string, any>) => api.get('/transactions', { params }),
  create: (data: any) => api.post('/transactions', data),
  update: (id: string, data: any) => api.patch(`/transactions/${id}`, data),
  delete: (id: string) => api.delete(`/transactions/${id}`),
  sources: () => api.get('/transactions/sources'),
}

// ─── Categories ───────────────────────────────────────────────────────────────
export const categoriesAPI = {
  list: () => api.get('/categories'),
  create: (data: any) => api.post('/categories', data),
  update: (id: string, data: any) => api.patch(`/categories/${id}`, data),
  delete: (id: string) => api.delete(`/categories/${id}`),
}

// ─── Investments ──────────────────────────────────────────────────────────────
export const investmentsAPI = {
  list: () => api.get('/investments'),
  create: (data: any) => api.post('/investments', data),
  update: (id: string, data: any) => api.patch(`/investments/${id}`, data),
  delete: (id: string) => api.delete(`/investments/${id}`),
}

// ─── Dashboard ────────────────────────────────────────────────────────────────
export const dashboardAPI = {
  summary: (params?: Record<string, any>) =>
    api.get('/dashboard/summary', { params }),
  categoryBreakdown: (params?: Record<string, any>) =>
    api.get('/dashboard/category-breakdown', { params }),
  monthlyTrend: (months?: number) =>
    api.get('/dashboard/monthly-trend', { params: { months } }),
  availableMonths: () => api.get('/dashboard/available-months'),
  debtsSummary: () => api.get('/dashboard/debts-summary'),
}

// ─── AI ───────────────────────────────────────────────────────────────────────
export const aiAPI = {
  insights: (month?: number, year?: number) =>
    api.get('/ai/insights', { params: { month, year } }),
  classify: (transactionId: string) =>
    api.post(`/ai/classify/${transactionId}`),
}

// ─── Import ───────────────────────────────────────────────────────────────────
export const importAPI = {
  upload: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return api.post('/imports/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120000,
    })
  },
}

// ─── Debts ────────────────────────────────────────────────────────────────────
export const debtsAPI = {
  list: (activeOnly = true) => api.get('/debts', { params: { active_only: activeOnly } }),
  create: (data: any) => api.post('/debts', data),
  update: (id: string, data: any) => api.patch(`/debts/${id}`, data),
  delete: (id: string) => api.delete(`/debts/${id}`),
  summary: () => api.get('/debts/summary'),
}

export default api
