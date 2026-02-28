// api/documents.js — Reference document API calls
import api from './client'

export const listDocuments = () => api.get('/docs')
export const getDocument = (id) => api.get(`/docs/${id}`)
export const deleteDocument = (id) => api.delete(`/docs/${id}`)
export const listChunks = (id) => api.get(`/docs/${id}/chunks`)

export const uploadDocument = (file, docType = 'policy', versionLabel = '') => {
    const form = new FormData()
    form.append('file', file)
    form.append('doc_type', docType)
    if (versionLabel) form.append('version_label', versionLabel)
    return api.post('/docs/upload', form, {
        headers: { 'Content-Type': 'multipart/form-data' },
    })
}
