// pages/Login.jsx — Gen Z aesthetic
// Unbounded display font · acid lime #C8FF00 · full black · marquee ticker
import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'

// Carousel slides
const SLIDES = [
    {
        tag: '01 / citation-grounded',
        headline: 'Every answer cites the exact doc section.',
        body: 'AI finds the paragraph, quotes the reference. Auditors love it.',
    },
    {
        tag: '02 / unknowns flagged',
        headline: '"Not found" is not a surprise anymore.',
        body: 'Questions with no evidence are auto-flagged so you can escalate fast.',
    },
    {
        tag: '03 / export-ready',
        headline: 'One click to Word or PDF.',
        body: 'Ready-to-send formatted doc with questions, answers, and citations.',
    },
    {
        tag: '04 / confidence scored',
        headline: 'You see how sure the AI is.',
        body: 'Every answer gets a confidence score so you review the right ones first.',
    },
]

// Scrolling marquee
const TICKER = '92% accuracy  ·  ≈14s per question  ·  Claude 3.5 Sonnet  ·  FAISS RAG  ·  SOC2 ready  ·  no more copy-paste  ·  '

function Marquee() {
    return (
        <div style={{ overflow: 'hidden', borderTop: '1px solid #1a1a1a', borderBottom: '1px solid #1a1a1a' }}>
            <div style={{
                display: 'flex', whiteSpace: 'nowrap',
                animation: 'ticker 18s linear infinite',
                padding: '10px 0',
            }}>
                {[0, 1].map(i => (
                    <span key={i} style={{
                        fontFamily: "'Space Mono', monospace",
                        fontSize: 11, color: '#555',
                        flexShrink: 0,
                    }}>
                        {TICKER.repeat(4)}
                    </span>
                ))}
            </div>
            <style>{`
        @keyframes ticker {
          from { transform: translateX(0); }
          to   { transform: translateX(-50%); }
        }
      `}</style>
        </div>
    )
}

// Auto-advance carousel
function Carousel() {
    const [idx, setIdx] = useState(0)
    const [fading, setFading] = useState(false)

    useEffect(() => {
        const id = setInterval(() => {
            setFading(true)
            setTimeout(() => {
                setIdx(i => (i + 1) % SLIDES.length)
                setFading(false)
            }, 300)
        }, 3200)
        return () => clearInterval(id)
    }, [])

    const slide = SLIDES[idx]

    const go = (i) => {
        if (i === idx) return
        setFading(true)
        setTimeout(() => { setIdx(i); setFading(false) }, 250)
    }

    return (
        <div style={{ marginTop: 40 }}>
            {/* Slide content */}
            <div style={{
                opacity: fading ? 0 : 1, transition: 'opacity 0.3s ease',
                minHeight: 100,
            }}>
                <div style={{
                    fontFamily: "'Space Mono', monospace",
                    fontSize: 10, color: '#C8FF00',
                    letterSpacing: '0.08em', marginBottom: 12,
                    textTransform: 'uppercase',
                }}>{slide.tag}</div>
                <div style={{
                    fontSize: 16, fontWeight: 600, color: '#ffffff',
                    lineHeight: 1.4, marginBottom: 8, letterSpacing: '-0.02em',
                }}>{slide.headline}</div>
                <div style={{ fontSize: 13, color: '#aaaaaa', lineHeight: 1.65 }}>{slide.body}</div>
            </div>

            {/* Dot indicators */}
            <div style={{ display: 'flex', gap: 6, marginTop: 20 }}>
                {SLIDES.map((_, i) => (
                    <button key={i} onClick={() => go(i)}
                        style={{
                            width: i === idx ? 20 : 6, height: 6,
                            borderRadius: 3, border: 'none', cursor: 'pointer',
                            background: i === idx ? '#C8FF00' : '#2a2a2a',
                            transition: 'width 0.35s cubic-bezier(0.16,1,0.3,1), background 0.2s',
                            padding: 0,
                        }} />
                ))}
            </div>
        </div>
    )
}

export default function Login() {
    const [mode, setMode] = useState('login')
    const [email, setEmail] = useState('')
    const [pass, setPass] = useState('')
    const [loading, setLoad] = useState(false)
    const [error, setError] = useState('')
    const [success, setSucc] = useState('')
    const { signIn, signUp } = useAuthStore()
    const navigate = useNavigate()

    const submit = async (e) => {
        e.preventDefault(); setError(''); setSucc(''); setLoad(true)
        try {
            if (mode === 'login') { await signIn(email, pass); navigate('/welcome') }
            else { await signUp(email, pass); setSucc('check your email, then come back and sign in ↩') }
        } catch (err) { setError(err.message || 'something went wrong') }
        finally { setLoad(false) }
    }

    const inputStyle = {
        width: '100%', background: 'transparent',
        border: 'none', borderBottom: '1px solid #222',
        padding: '10px 0', fontSize: 15, color: '#ededed',
        outline: 'none', fontFamily: "'DM Sans', sans-serif",
        caretColor: '#C8FF00', transition: 'border-color 0.15s',
        fontWeight: 400,
    }

    return (
        <div style={{ display: 'flex', minHeight: '100vh', fontFamily: "'Space Grotesk', sans-serif", background: '#0A0A0A' }}>

            {/* ── LEFT PANEL ───────────────────────────────────── */}
            <div style={{
                width: '52%', display: 'flex', flexDirection: 'column',
                borderRight: '1px solid #141414',
                position: 'relative', overflow: 'hidden',
            }} className="hidden lg:flex">

                {/* Top: Logo */}
                <div style={{ padding: '32px 48px', display: 'flex', alignItems: 'center', gap: 10, borderBottom: '1px solid #141414' }}>
                    <div style={{
                        width: 26, height: 26, background: '#C8FF00', borderRadius: 5,
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                    }}>
                        <span style={{ color: '#000', fontSize: 10, fontWeight: 900, fontFamily: "'Space Mono', monospace" }}>EV</span>
                    </div>
                    <span style={{ color: '#333', fontSize: 13, fontWeight: 500 }}>EduVault</span>
                </div>

                {/* Middle: BIG type */}
                <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: '0 48px' }}>
                    <div style={{
                        fontFamily: "'Unbounded', sans-serif",
                        fontWeight: 900,
                        fontSize: 'clamp(42px, 5.5vw, 70px)',
                        lineHeight: 1,
                        letterSpacing: '-0.03em',
                        color: '#ffffff',
                        marginBottom: 32,
                    }}>
                        STOP<br />
                        WRITING<br />
                        ANSWERS<br />
                        <span style={{ color: '#C8FF00' }}>YOURSELF.</span>
                    </div>

                    {/* Sub — white */}
                    <p style={{ color: '#cccccc', fontSize: 14, lineHeight: 1.7, maxWidth: 340, marginBottom: 0 }}>
                        upload your policy docs. eduvault reads them, finds the right paragraphs, and drafts every answer with citations. you just review and export.
                    </p>

                    {/* Carousel */}
                    <Carousel />
                </div>

                {/* Bottom: ticker */}
                <Marquee />
            </div>

            {/* ── RIGHT PANEL ──────────────────────────────────── */}
            <div style={{
                flex: 1, display: 'flex', flexDirection: 'column',
                justifyContent: 'center',
                padding: '48px 64px',
                background: '#0A0A0A',
                fontFamily: "'DM Sans', sans-serif",
            }}>
                {/* Mobile logo */}
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 40 }}
                    className="lg:hidden">
                    <div style={{ width: 24, height: 24, background: '#C8FF00', borderRadius: 4, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                        <span style={{ color: '#000', fontSize: 9, fontWeight: 900, fontFamily: "'Space Mono',monospace" }}>EV</span>
                    </div>
                    <span style={{ color: '#555', fontSize: 13 }}>EduVault</span>
                </div>

                <div style={{ maxWidth: 380, width: '100%' }}>

                    {/* Heading */}
                    <h2 style={{
                        fontFamily: "'DM Sans', sans-serif",
                        fontSize: 26, fontWeight: 700,
                        letterSpacing: '-0.04em', color: '#fff',
                        marginBottom: 8, lineHeight: 1.1,
                    }}>
                        {mode === 'login' ? 'welcome back.' : 'let\'s go.'}
                    </h2>
                    <p style={{ color: '#555', fontSize: 13, marginBottom: 40, fontFamily: "'DM Sans', sans-serif", fontWeight: 400, letterSpacing: '-0.01em' }}>
                        {mode === 'login'
                            ? 'sign in to your workspace'
                            : 'create an account, it\'s free'}
                    </p>

                    {/* Error / Success */}
                    {error && (
                        <div style={{
                            background: 'rgba(255,48,0,0.08)', border: '1px solid rgba(255,48,0,0.2)',
                            borderRadius: 6, padding: '10px 14px', color: '#FF3000',
                            fontSize: 13, marginBottom: 20, fontFamily: "'Space Mono', monospace",
                        }}>
                            ⚠ {error}
                        </div>
                    )}
                    {success && (
                        <div style={{
                            background: 'rgba(200,255,0,0.06)', border: '1px solid rgba(200,255,0,0.2)',
                            borderRadius: 6, padding: '10px 14px', color: '#C8FF00',
                            fontSize: 13, marginBottom: 20, fontFamily: "'Space Mono', monospace",
                        }}>
                            ✓ {success}
                        </div>
                    )}

                    <form onSubmit={submit}>
                        {/* Email */}
                        <div style={{ marginBottom: 28 }}>
                            <label style={{ display: 'block', fontSize: 11, color: '#555', marginBottom: 8, fontFamily: "'Space Mono', monospace", letterSpacing: '0.06em' }}>
                                EMAIL
                            </label>
                            <input
                                type="email" required value={email}
                                placeholder="you@company.com"
                                onChange={e => setEmail(e.target.value)}
                                style={inputStyle}
                                onFocus={e => e.target.style.borderColor = '#C8FF00'}
                                onBlur={e => e.target.style.borderColor = '#222'}
                            />
                        </div>

                        {/* Password */}
                        <div style={{ marginBottom: 36 }}>
                            <label style={{ display: 'block', fontSize: 11, color: '#555', marginBottom: 8, fontFamily: "'Space Mono', monospace", letterSpacing: '0.06em' }}>
                                PASSWORD
                            </label>
                            <input
                                type="password" required value={pass}
                                placeholder="••••••••"
                                onChange={e => setPass(e.target.value)}
                                style={inputStyle}
                                onFocus={e => e.target.style.borderColor = '#C8FF00'}
                                onBlur={e => e.target.style.borderColor = '#222'}
                            />
                        </div>

                        {/* CTA — acid lime button */}
                        <button
                            type="submit" disabled={loading}
                            style={{
                                width: '100%',
                                background: loading ? '#888' : '#C8FF00',
                                color: '#000',
                                border: 'none', borderRadius: 6,
                                padding: '14px 20px',
                                fontSize: 14, fontWeight: 700,
                                fontFamily: "'Unbounded', sans-serif",
                                letterSpacing: '-0.02em',
                                cursor: loading ? 'not-allowed' : 'pointer',
                                transition: 'background 0.15s, transform 0.1s',
                                display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
                            }}
                            onMouseEnter={e => { if (!loading) { e.currentTarget.style.background = '#b8ef00'; e.currentTarget.style.transform = 'translateY(-1px)' } }}
                            onMouseLeave={e => { e.currentTarget.style.background = loading ? '#888' : '#C8FF00'; e.currentTarget.style.transform = 'none' }}
                            onMouseDown={e => { e.currentTarget.style.transform = 'scale(0.98)' }}
                            onMouseUp={e => { e.currentTarget.style.transform = 'translateY(-1px)' }}>
                            {loading
                                ? 'loading...'
                                : mode === 'login' ? 'sign in →' : 'create account →'
                            }
                        </button>
                    </form>

                    <p style={{ marginTop: 24, fontSize: 14, color: '#666', fontFamily: "'Fraunces', serif", fontWeight: 300 }}>
                        {mode === 'login' ? 'no account? ' : 'already have one? '}
                        <button
                            onClick={() => { setMode(m => m === 'login' ? 'signup' : 'login'); setError(''); setSucc('') }}
                            style={{
                                color: '#C8FF00', fontWeight: 500, background: 'none', border: 'none',
                                cursor: 'pointer', fontSize: 14, fontFamily: "'Fraunces', serif",
                                textDecoration: 'underline', textUnderlineOffset: 3,
                            }}>
                            {mode === 'login' ? 'sign up free' : 'sign in'}
                        </button>
                    </p>

                    <p style={{ marginTop: 48, fontSize: 11, color: '#222', fontFamily: "'Space Mono', monospace", lineHeight: 1.8 }}>
                        powered by Supabase + Claude 3.5<br />
                        your docs never leave your org
                    </p>
                </div>
            </div>
        </div>
    )
}
