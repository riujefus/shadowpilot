import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const apiService = {
  // Status
  getStatus: () => api.get('/status/'),
  getWorkersStatus: () => api.get('/status/workers'),
  getModelsStatus: () => api.get('/status/models'),

  // Bot Control
  startBot: () => api.post('/bot/start'),
  stopBot: () => api.post('/bot/stop'),
  pauseBot: () => api.post('/bot/pause'),
  resumeBot: () => api.post('/bot/resume'),
  createWorker: (data: any) => api.post('/bot/workers', data),
  deleteWorker: (workerId: string) => api.delete(`/bot/workers/${workerId}`),
  pauseWorker: (workerId: string) => api.post(`/bot/workers/${workerId}/pause`),
  resumeWorker: (workerId: string) => api.post(`/bot/workers/${workerId}/resume`),
  stopWorker: (workerId: string) => api.post(`/bot/workers/${workerId}/stop`),

  // Models
  listModels: () => api.get('/models/'),
  discoverModels: () => api.get('/models/discovery'),
  pullModel: (modelName: string) => api.post('/models/pull', { model_name: modelName }),
  deleteModel: (modelName: string) => api.delete(`/models/${modelName}`),
  getModelInfo: (modelName: string) => api.get(`/models/${modelName}`),
  switchModel: (modelType: string, modelName: string) => api.post('/models/switch', { model_type: modelType, model_name: modelName }),
  getActiveModels: () => api.get('/models/active/current'),

  // Screenshots
  takeScreenshot: (data: any) => api.post('/screenshots/', data),
  listScreenshots: (workerId?: string, limit?: number) => api.get('/screenshots/', { params: { worker_id: workerId, limit } }),
  getScreenshot: (screenshotId: number) => api.get(`/screenshots/${screenshotId}`),

  // Activities
  getActivities: (workerId?: string, limit?: number) => api.get('/activities/', { params: { worker_id: workerId, limit } }),
  getSessionActivities: (sessionId: string, limit?: number) => api.get(`/activities/session/${sessionId}`, { params: { limit } }),
  getActivityStats: (hours?: number) => api.get('/activities/stats/overview', { params: { hours } }),

  // Analytics
  getEngagementPatterns: (workerId: string, hours?: number) => api.get(`/analytics/engagement/${workerId}`, { params: { hours } }),
  getContentCategories: (workerId: string, hours?: number) => api.get(`/analytics/content/${workerId}`, { params: { hours } }),
  getMoodPatterns: (workerId: string, hours?: number) => api.get(`/analytics/mood/${workerId}`, { params: { hours } }),
  getInteractionTimeline: (workerId: string, hours?: number) => api.get(`/analytics/timeline/${workerId}`, { params: { hours } }),
  getRelationshipHeatmap: (workerId: string, hours?: number) => api.get(`/analytics/heatmap/${workerId}`, { params: { hours } }),
  getInterestRadar: (workerId: string, hours?: number) => api.get(`/analytics/radar/${workerId}`, { params: { hours } }),
  getAnalyticsSuggestions: (workerId: string) => api.get(`/analytics/suggestions/${workerId}`),

  // Conversation
  getSuggestions: (context: string, message: string, tone: string) => api.post('/conversation/suggestions', { context, message, tone }),
  getToneVariants: (message: string, tones?: string[]) => api.post('/conversation/tone-variants', { message, tones }),
  summarizeConversation: (messages: any[]) => api.post('/conversation/summarize', { messages }),
  analyzeSentiment: (text: string) => api.post('/conversation/sentiment', null, { params: { text } }),
  detectIntent: (text: string) => api.post('/conversation/intent', null, { params: { text } }),

  // Memory
  createSession: (data: any) => api.post('/memory/sessions', data),
  getSession: (sessionId: string) => api.get(`/memory/sessions/${sessionId}`),
  listSessions: (workerId?: string, limit?: number) => api.get('/memory/sessions', { params: { worker_id: workerId, limit } }),
  createNote: (data: any) => api.post('/memory/notes', data),
  listNotes: (category?: string) => api.get('/memory/notes', { params: { category } }),
  searchNotes: (query: string) => api.get('/memory/notes/search', { params: { query } }),
  storeSetting: (data: any) => api.post('/memory/settings', data),
  getSetting: (key: string) => api.get(`/memory/settings/${key}`),
  getAllSettings: (category?: string) => api.get('/memory/settings', { params: { category } }),
  getWorkerContext: (workerId: string) => api.get(`/memory/context/${workerId}`),

  // Tasks
  createTask: (data: any) => api.post('/tasks/', data),
  listTasks: (workerId?: string, status?: string, limit?: number) => api.get('/tasks/', { params: { worker_id: workerId, status, limit } }),
  getTask: (taskId: number) => api.get(`/tasks/${taskId}`),

  // Metrics
  getMetricsOverview: () => api.get('/metrics/'),
  getMetric: (metricName: string, hours?: number, workerId?: string) => api.get(`/metrics/${metricName}`, { params: { hours, worker_id: workerId } }),
  getActivityMetrics: (hours?: number) => api.get('/metrics/activity/stats', { params: { hours } }),

  // Embedded browser bridge
  navigateBrowser: (url: string, workerId: string) => api.post('/browser/navigate', { worker_id: workerId, url }),
  getLiveScreenshot: (workerId: string) => api.post('/browser/screenshot-live', { worker_id: workerId }),
  getDomSnapshot: (workerId: string) => api.get(`/browser/dom/${workerId}`),
};

export default api;
