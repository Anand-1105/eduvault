// api/client.js — Axios instance that auto-attaches the Supabase JWT
import axios from 'axios'
import { supabase } from '../lib/supabaseClient'

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
    headers: { 'Content-Type': 'application/json' },
})

// Attach the current session JWT to every request
api.interceptors.request.use(async (config) => {
    const { data: { session } } = await supabase.auth.getSession()
    if (session?.access_token) {
        config.headers.Authorization = `Bearer ${session.access_token}`
    }
    return config
})

export default api
