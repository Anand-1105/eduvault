// pages/Profile.jsx — Centered, Minimal Flat Design Profile
import { useAuthStore } from '../store/authStore'
import { useNavigate } from 'react-router-dom'
import { User, Shield, CreditCard, Key, LogOut } from 'lucide-react'

export default function Profile() {
    const { user, signOut } = useAuthStore()
    const navigate = useNavigate()

    return (
        <div style={{ padding: '48px 40px', maxWidth: 600, margin: '0 auto' }}>

            {/* Header */}
            <div style={{ marginBottom: 32, textAlign: 'center' }}>
                <div style={{ width: 64, height: 64, borderRadius: 32, background: 'var(--surface-hover)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 16px', border: '1px solid var(--border)' }}>
                    <User size={32} style={{ color: 'var(--text-tertiary)' }} />
                </div>
                <h1 style={{ fontSize: 24, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>Profile Settings</h1>
                <p style={{ fontSize: 13, color: 'var(--text-secondary)', margin: 0 }}>Manage your account details and workspace preferences.</p>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>

                {/* Account Details */}
                <section>
                    <h2 style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
                        <User size={14} style={{ color: 'var(--text-tertiary)' }} /> Account Details
                    </h2>
                    <div className="card" style={{ padding: 20 }}>
                        <div style={{ marginBottom: 16 }}>
                            <label style={{ fontSize: 12, fontWeight: 500, color: 'var(--text-secondary)', display: 'block', marginBottom: 8 }}>Email Address</label>
                            <input value={user?.email || 'user@example.com'} readOnly disabled className="field" style={{ opacity: 0.7, cursor: 'not-allowed' }} />
                        </div>
                        <div>
                            <label style={{ fontSize: 12, fontWeight: 500, color: 'var(--text-secondary)', display: 'block', marginBottom: 8 }}>Role</label>
                            <div className="pill pill-brand">Workspace Admin</div>
                        </div>
                    </div>
                </section>

                {/* API Keys (Mock) */}
                <section>
                    <h2 style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
                        <Key size={14} style={{ color: 'var(--text-tertiary)' }} /> API Keys
                    </h2>
                    <div className="card" style={{ padding: 20 }}>
                        <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 16 }}>Use these keys to authenticate API requests from your own applications.</p>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                            <input value="sk_test_••••••••••••••••••••••" readOnly disabled className="field" style={{ fontFamily: "'Space Mono', monospace" }} />
                            <button className="btn-secondary">Create Key</button>
                        </div>
                    </div>
                </section>

                {/* Subscription (Mock) */}
                <section>
                    <h2 style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
                        <CreditCard size={14} style={{ color: 'var(--text-tertiary)' }} /> Billing & Plan
                    </h2>
                    <div className="card" style={{ padding: 20, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <div>
                            <div style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>Free Tier</div>
                            <div style={{ fontSize: 12, color: 'var(--text-tertiary)' }}>50 documents / 200 questions per month</div>
                        </div>
                        <button className="btn-primary" onClick={() => navigate('/upgrade')}>Upgrade Plan</button>
                    </div>
                </section>

                <section style={{ marginTop: 24, textAlign: 'center' }}>
                    <button onClick={signOut} className="btn-ghost" style={{ color: 'var(--danger)' }}>
                        <LogOut size={14} /> Sign out of everything
                    </button>
                </section>

            </div>
        </div>
    )
}
