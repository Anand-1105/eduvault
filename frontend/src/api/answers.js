// api/answers.js — Answer generation, editing, versioning API calls
import api from './client'

export const listAnswers = (qid) => api.get(`/questionnaires/${qid}/answers`)
export const getAnswer = (id) => api.get(`/answers/${id}`)
export const editAnswer = (id, text) => api.patch(`/answers/${id}`, { answer_text: text })
export const regenerateAnswer = (id) => api.post(`/answers/${id}/regenerate`)
export const listVersions = (id) => api.get(`/answers/${id}/versions`)
export const restoreVersion = (aid, vid) => api.post(`/answers/${aid}/restore/${vid}`)
