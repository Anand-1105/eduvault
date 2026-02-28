// api/questionnaires.js — All questionnaire + questions API calls
import api from './client'

export const createQuestionnaire = (data) => api.post('/questionnaires', data)
export const listQuestionnaires = () => api.get('/questionnaires')
export const getQuestionnaire = (id) => api.get(`/questionnaires/${id}`)
export const updateQuestionnaire = (id, data) => api.patch(`/questionnaires/${id}`, data)
export const deleteQuestionnaire = (id) => api.delete(`/questionnaires/${id}`)
export const generateAnswers = (id) => api.post(`/questionnaires/${id}/generate`)
export const getCoverage = (id) => api.get(`/questionnaires/${id}/coverage`)

// Questions
export const listQuestions = (qid) => api.get(`/questionnaires/${qid}/questions`)
export const addQuestion = (qid, data) => api.post(`/questionnaires/${qid}/questions`, data)
export const importQuestions = (qid, items) => api.post(`/questionnaires/${qid}/questions/import`, items)
export const deleteQuestion = (id) => api.delete(`/questions/${id}`)
