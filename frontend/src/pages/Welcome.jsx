// pages/Welcome.jsx — Minimal, sleek, readable. Zinc-dark palette. No neon.
import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { Upload, FileQuestion, CheckSquare, ArrowRight } from 'lucide-react'

const F = "'Plus Jakarta Sans', sans-serif"

const STEPS = [
    {
        num: '01',
        icon: Upload,
        title: 'Upload reference docs',
        desc: 'PDF or TXT files — your policies, certs, architecture docs. We index and embed them for search.',
        to: '/docs',
        cta: 'Upload now',
    },
    {
        num: '02',
        icon: FileQuestion,
        title: 'Paste your questionnaire',
        desc: 'Drop in vendor security questions. Claude finds relevant paragraphs from your docs and writes cited answers.',
        to: '/questionnaires/new',
        cta: 'Create one',
    },
    {
        num: '03',
        icon: CheckSquare,
        title: 'Review and export',
        desc: 'Edit answers, check confidence scores, flag gaps, then download as Word or PDF.',
        to: '/',
        cta: 'Go to dashboard',
    },
]

export default function Welcome() {
    const { user } = useAuthStore()
    const navigate = useNavigate()
    const [vis, setVis] = useState(false)
    useEffect(() => { const t = setTimeout(() => setVis(true), 60); return () => clearTimeout(t) }, [])

    const firstName = user?.email?.split('@')[0] || 'there'

    return (
        <div style={{
            minHeight: '100vh',
            background: '#111113',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            padding: '48px 24px',
            fontFamily: F,
        }}>
            <div style={{
                maxWidth: 560, width: '100%',
                opacity: vis ? 1 : 0,
                transform: vis ? 'none' : 'translateY(14px)',
                transition: 'opacity 0.5s ease, transform 0.5s ease',
            }}>

                {/* Logo mark */}
                <div style={{ marginBottom: 40 }}>
                    <div style={{
                        width: 36, height: 36, background: '#27272A', borderRadius: 9,
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        border: '1px solid #3F3F46',
                    }}>
                        <span style={{ fontFamily: "'Space Mono', monospace", fontSize: 11, fontWeight: 700, color: '#F4F4F5' }}>EV</span>
                    </div>
                </div>

                {/* Heading */}
                <h1 style={{
                    fontSize: 26, fontWeight: 700,
                    color: '#F4F4F5', letterSpacing: '-0.025em',
                    lineHeight: 1.2, marginBottom: 8,
                }}>
                    Welcome, {firstName}
                </h1>
                <p style={{ fontSize: 14, color: '#71717A', lineHeight: 1.65, marginBottom: 36, maxWidth: 400 }}>
                    EduVault answers security questionnaires from your own reference documents — automatically, with citations.
                </p>

                {/* Step list */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: 1, marginBottom: 32 }}>
                    {STEPS.map((s, i) => {
                        const Icon = s.icon
                        return (
                            <Link key={i} to={s.to} style={{
                                display: 'flex', alignItems: 'flex-start', gap: 14,
                                padding: '16px 18px',
                                background: '#18181B',
                                border: '1px solid #27272A',
                                borderRadius: i === 0 ? '10px 10px 3px 3px' : i === 2 ? '3px 3px 10px 10px' : '3px',
                                textDecoration: 'none',
                                transition: 'background 0.12s, border-color 0.12s',
                                opacity: vis ? 1 : 0,
                                transform: vis ? 'none' : 'translateY(8px)',
                                transitionDelay: `${0.06 + i * 0.07}s`,
                            }}
                                onMouseEnter={e => { e.currentTarget.style.background = '#1F1F23'; e.currentTarget.style.borderColor = '#3F3F46' }}
                                onMouseLeave={e => { e.currentTarget.style.background = '#18181B'; e.currentTarget.style.borderColor = '#27272A' }}>

                                <div style={{
                                    width: 32, height: 32, borderRadius: 8, flexShrink: 0,
                                    background: '#27272A', border: '1px solid #3F3F46',
                                    display: 'flex', alignItems: 'center', justifyContent: 'center', marginTop: 1,
                                }}>
                                    <Icon size={14} style={{ color: '#A1A1AA' }} />
                                </div>

                                <div style={{ flex: 1, minWidth: 0 }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 3 }}>
                                        <span style={{
                                            fontFamily: "'Space Mono', monospace",
                                            fontSize: 9, color: '#52525B', letterSpacing: '0.06em',
                                        }}>{s.num}</span>
                                        <span style={{ fontSize: 13, fontWeight: 600, color: '#E4E4E7', letterSpacing: '-0.01em' }}>{s.title}</span>
                                    </div>
                                    <p style={{ fontSize: 12, color: '#52525B', lineHeight: 1.6, margin: 0 }}>{s.desc}</p>
                                </div>

                                <span style={{ fontSize: 11, color: '#52525B', flexShrink: 0, alignSelf: 'center', paddingLeft: 8 }}>
                                    {s.cta} →
                                </span>
                            </Link>
                        )
                    })}
                </div>

                {/* CTA */}
                <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                    <Link to="/docs" style={{
                        display: 'inline-flex', alignItems: 'center', gap: 6,
                        background: '#F4F4F5', color: '#09090B',
                        padding: '9px 16px', borderRadius: 8,
                        fontSize: 13, fontWeight: 600, textDecoration: 'none',
                        transition: 'background 0.12s',
                    }}
                        onMouseEnter={e => e.currentTarget.style.background = '#D4D4D8'}
                        onMouseLeave={e => e.currentTarget.style.background = '#F4F4F5'}>
                        Get started <ArrowRight size={13} />
                    </Link>
                    <button onClick={() => navigate('/')} style={{
                        background: 'none', border: 'none', cursor: 'pointer',
                        fontSize: 13, color: '#3F3F46', fontFamily: F,
                        transition: 'color 0.12s',
                    }}
                        onMouseEnter={e => e.currentTarget.style.color = '#71717A'}
                        onMouseLeave={e => e.currentTarget.style.color = '#3F3F46'}>
                        Skip to dashboard
                    </button>
                </div>
            </div>
        </div>
    )
}
