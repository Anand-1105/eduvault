// lib/supabaseClient.js — Supabase JS client singleton
import { createClient } from '@supabase/supabase-js'

const SUPABASE_URL = import.meta.env.VITE_SUPABASE_URL
const SUPABASE_ANON = import.meta.env.VITE_SUPABASE_ANON_KEY

if (!SUPABASE_URL || !SUPABASE_ANON) {
    console.error('Missing Supabase env vars. Copy .env.example → .env.local')
}

export const supabase = createClient(SUPABASE_URL, SUPABASE_ANON)
