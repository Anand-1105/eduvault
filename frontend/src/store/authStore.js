// store/authStore.js — Zustand global auth store
// Includes a DEMO bypass for demo@example.com / demo123 (Supabase unavailable)
import { create } from 'zustand'
import { supabase } from '../lib/supabaseClient'

const DEMO_EMAIL = 'demo@example.com'
const DEMO_PASS = 'demo123'
const DEMO_USER = { id: 'demo-user-001', email: DEMO_EMAIL, role: 'anon' }

export const useAuthStore = create((set) => ({
    user: null,
    session: null,
    loading: true,

    init: async () => {
        // Check demo session persisted in sessionStorage
        const demoSession = sessionStorage.getItem('demo_session')
        if (demoSession) {
            set({ session: { access_token: 'demo' }, user: DEMO_USER, loading: false })
            return
        }
        // Load existing Supabase session on app boot
        try {
            const { data: { session } } = await supabase.auth.getSession()
            set({ session, user: session?.user ?? null, loading: false })
            supabase.auth.onAuthStateChange((_event, session) => {
                set({ session, user: session?.user ?? null })
            })
        } catch {
            set({ loading: false })
        }
    },

    signIn: async (email, password) => {
        // Demo/Test bypass
        if (email === DEMO_EMAIL && password === DEMO_PASS) {
            sessionStorage.setItem('demo_session', 'demo')
            set({ session: { access_token: 'demo' }, user: DEMO_USER })
            return { user: DEMO_USER }
        }
        if (email.startsWith('test') && password === 'test123') {
            const suffix = email.replace('test', '').split('@')[0] || '1'
            const token = `test-user-${suffix}`
            const user = { id: `test-id-${suffix}`, email, role: 'admin' }
            sessionStorage.setItem('demo_session', token)
            set({ session: { access_token: token }, user })
            return { user }
        }
        const { data, error } = await supabase.auth.signInWithPassword({ email, password })
        if (error) throw error
        set({ session: data.session, user: data.user })
        return data
    },

    signUp: async (email, password) => {
        // Redirect to sign in for demo/test accounts
        if (email.startsWith('test') || email === DEMO_EMAIL) {
            return { user: { email }, message: 'Test accounts auto-approved. Please Sign In.' }
        }
        const { data, error } = await supabase.auth.signUp({ email, password })
        if (error) throw error
        return data
    },

    signOut: async () => {
        sessionStorage.removeItem('demo_session')
        try { await supabase.auth.signOut() } catch { }
        set({ session: null, user: null })
    },
}))
