// components/Layout.jsx — Ultra-minimal flat Linear-style sidebar
import { useEffect } from 'react'
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { LayoutDashboard, FileText, PlusCircle, User, LogOut, Command, ShieldCheck, Activity } from 'lucide-react'

export default function Layout() {
    const { session, signOut } = useAuthStore()
    const navigate = useNavigate()
    const location = useLocation()

    useEffect(() => {
        if (!session) navigate('/auth')
    }, [session, navigate])

    if (!session) return null

    const _nav = [
        { name: 'Dashboard', path: '/', icon: LayoutDashboard },
        { name: 'Documents', path: '/docs', icon: FileText },
        { name: 'New Request', path: '/questionnaires/new', icon: PlusCircle },
    ]

    return (
        <div style={{ display: 'flex', minHeight: '100vh', background: 'var(--background)' }}>
            {/* ── Ultra-Slim Flat Sidebar ── */}
            <nav style={{
                width: 240, borderRight: '1px solid var(--border)',
                display: 'flex', flexDirection: 'column', padding: '24px 16px',
                background: 'var(--background)', zIndex: 10
            }}>

                {/* Brand */}
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '0 8px', marginBottom: 32 }}>
                    <div style={{
                        width: 24, height: 24, borderRadius: 4, background: 'var(--text-primary)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--background)'
                    }}>
                        <Command size={14} strokeWidth={3} />
                    </div>
                    <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', letterSpacing: '-0.01em' }}>
                        EduVault AI<span style={{ color: 'var(--text-tertiary)', fontWeight: 400 }}> / SecOps</span>
                    </span>
                </div>

                {/* Links */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: 4, flex: 1 }}>
                    <div style={{ fontSize: 11, fontWeight: 500, color: 'var(--text-tertiary)', padding: '0 8px', marginBottom: 8, marginTop: 8 }}>Workspace</div>

                    {_nav.map((item) => {
                        const active = location.pathname === item.path || (item.path !== '/' && location.pathname.startsWith(item.path))
                        return (
                            <Link key={item.path} to={item.path} style={{
                                display: 'flex', alignItems: 'center', gap: 10, padding: '8px',
                                borderRadius: 6, textDecoration: 'none', position: 'relative',
                                background: active ? 'var(--surface)' : 'transparent',
                                color: active ? 'var(--text-primary)' : 'var(--text-secondary)',
                                transition: 'background 0.1s, color 0.1s'
                            }} onMouseEnter={e => { if (!active) { e.currentTarget.style.background = 'var(--surface)'; e.currentTarget.style.color = 'var(--text-primary)' } }}
                                onMouseLeave={e => { if (!active) { e.currentTarget.style.background = 'transparent'; e.currentTarget.style.color = 'var(--text-secondary)' } }}>
                                <item.icon size={14} strokeWidth={active ? 2.5 : 2} style={{ color: active ? 'var(--text-primary)' : 'var(--text-tertiary)' }} />
                                <span style={{ fontSize: 13, fontWeight: 500 }}>{item.name}</span>
                            </Link>
                        )
                    })}
                </div>

                {/* User profile */}
                <div style={{ borderTop: '1px solid var(--border)', paddingTop: 16, marginTop: 'auto' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px' }}>
                        <div style={{ width: 24, height: 24, borderRadius: 12, background: 'var(--surface-hover)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                            <User size={12} style={{ color: 'var(--text-tertiary)' }} />
                        </div>
                        <div style={{ flex: 1, minWidth: 0 }}>
                            <p style={{ fontSize: 12, fontWeight: 500, color: 'var(--text-secondary)', margin: 0, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                                {session?.user?.email || 'user@example.com'}
                            </p>
                        </div>
                        <button onClick={signOut} title="Sign out" style={{
                            background: 'none', border: 'none', color: 'var(--text-tertiary)', cursor: 'pointer',
                            display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 4, borderRadius: 4
                        }} onMouseEnter={e => { e.currentTarget.style.background = 'var(--surface)'; e.currentTarget.style.color = 'var(--text-primary)' }} onMouseLeave={e => { e.currentTarget.style.background = 'transparent'; e.currentTarget.style.color = 'var(--text-tertiary)' }}>
                            <LogOut size={14} />
                        </button>
                    </div>
                </div>
            </nav>

            {/* ── Main Content Area ── */}
            <main style={{ flex: 1, position: 'relative', overflowY: 'auto' }}>
                <Outlet />
            </main>
        </div>
    )
}
