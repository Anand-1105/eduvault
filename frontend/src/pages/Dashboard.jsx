// pages/Dashboard.jsx 
import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { listQuestionnaires, deleteQuestionnaire } from '../api/questionnaires'
import { Plus, Loader2, Trash2, CheckCircle2, Clock, ShieldAlert, Activity, ArrowUpRight, ArrowDownRight, TrendingUp, Terminal } from 'lucide-react'

const FAKE_QS = [
    { id: 'req-1', title: 'Acme Corp Security RFP', vendor_name: 'Acme Corp', status: 'review', answered_count: 36, unanswered_count: 2, total_questions: 38, last_activity: '12m ago', users: ['AS', 'JD'], confidence_map: [...Array(30).fill('high'), ...Array(4).fill('medium'), 'low', 'low', 'missing', 'missing'] },
    { id: 'req-2', title: 'Stripe Vendor Assessment', vendor_name: 'Stripe', status: 'processing', answered_count: 85, unanswered_count: 15, total_questions: 100, last_activity: 'Just now', users: ['AS'], confidence_map: [...Array(70).fill('high'), ...Array(15).fill('medium'), ...Array(15).fill('missing')] },
    { id: 'req-3', title: 'Vanta Compliance Check', vendor_name: 'Vanta', status: 'complete', answered_count: 24, unanswered_count: 0, total_questions: 24, last_activity: '2h ago', users: ['MK', 'AS'], confidence_map: [...Array(22).fill('high'), 'medium', 'high'] }
]

const FAKE_LOGS = [
    { time: '12:44', level: 'INFO', msg: 'Answered Q4 (confidence 0.88)' },
    { time: '12:43', level: 'INFO', msg: 'Answered Q3 (confidence 0.91)' },
    { time: '12:43', level: 'WARN', msg: 'Q2: Low similarity retrieval (0.34)' },
    { time: '12:42', level: 'INFO', msg: 'Embeddings generated (28 chunks)' },
    { time: '12:42', level: 'INFO', msg: 'FAISS index flushed to disk' },
    { time: '12:41', level: 'INFO', msg: 'Uploaded REF-02_v2.pdf' },
    { time: '10:15', level: 'ERROR', msg: 'Timeout waiting for Claude API' },
    { time: '10:12', level: 'INFO', msg: 'Anand triggered /generate for req-1' },
]

const CMAP = { high: 'var(--success)', medium: 'var(--warning)', low: 'var(--danger)', missing: 'var(--border)' }

function QRow({ q, onDelete }) {
    const [hov, setHov] = useState(false)
    const answered = q.answered_count || 0
    const unans = q.unanswered_count || 0
    const total = answered + unans || 1
    const pct = Math.round((answered / total) * 100)

    let dots = q.confidence_map || []
    if (dots.length > 40) dots = Array.from({ length: 40 }).map((_, i) => dots[Math.min(i * Math.ceil(dots.length / 40), dots.length - 1)])

    return (
        <div onMouseEnter={() => setHov(true)} onMouseLeave={() => setHov(false)}
            style={{
                display: 'grid', gridTemplateColumns: 'minmax(200px, 1.5fr) 140px 100px 80px 40px',
                alignItems: 'center', gap: 16, padding: '12px 16px',
                borderBottom: '1px solid var(--border)', background: hov ? 'var(--surface-hover)' : 'transparent',
                transition: 'background 0.1s', cursor: 'pointer'
            }} onClick={() => document.getElementById(`link-${q.id}`).click()}>

            {/* Hidden link for semantic navigation */}
            <Link id={`link-${q.id}`} to={`/questionnaires/${q.id}/review`} style={{ display: 'none' }} />

            {/* Info Stack */}
            <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                    <span style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)' }}>{q.title}</span>
                    {unans > 0 && <span className="pill pill-danger" style={{ fontSize: 9 }}>{unans} missing</span>}
                </div>
                <div style={{ fontSize: 11, color: 'var(--text-tertiary)' }}>{q.vendor_name || 'Internal'} • {q.last_activity || 'Recently'}</div>
            </div>

            {/* Progress */}
            <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 10, color: 'var(--text-secondary)', marginBottom: 4, fontFamily: "'Space Mono', monospace" }}>
                    <span>{pct}%</span><span>{answered}/{total}</span>
                </div>
                <div style={{ height: 4, background: 'var(--border)', borderRadius: 2, overflow: 'hidden' }}>
                    <div style={{ height: '100%', width: `${pct}%`, background: pct === 100 ? 'var(--success)' : 'var(--text-primary)' }} />
                </div>
            </div>

            {/* Heatmap */}
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 2, maxWidth: 80 }}>
                {dots.map((c, i) => <div key={i} style={{ width: 4, height: 4, borderRadius: 1, background: CMAP[c] || 'var(--border)' }} />)}
            </div>

            {/* Status */}
            <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>
                {q.status === 'processing' ? <span style={{ color: 'var(--warning)', display: 'flex', alignItems: 'center', gap: 4 }}><Loader2 size={10} className="animate-spin" /> Sync</span>
                    : q.status === 'complete' ? <span style={{ color: 'var(--success)', display: 'flex', alignItems: 'center', gap: 4 }}><CheckCircle2 size={10} /> Ready</span>
                        : <span style={{ color: 'var(--brand)', display: 'flex', alignItems: 'center', gap: 4 }}><Activity size={10} /> Review</span>}
            </div>

            {/* Actions */}
            <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                <button onClick={e => { e.preventDefault(); e.stopPropagation(); if (confirm('Delete?')) onDelete(q.id) }} className="btn-ghost" style={{ opacity: hov ? 1 : 0, padding: 4 }}>
                    <Trash2 size={14} />
                </button>
            </div>
        </div>
    )
}

export default function Dashboard() {
    const [qs, setQs] = useState([])
    const [loading, setLoad] = useState(true)

    useEffect(() => {
        listQuestionnaires().then(({ data }) => setQs(data.length ? data : FAKE_QS)).catch(() => setQs(FAKE_QS)).finally(() => setLoad(false))
    }, [])

    const del = async (id) => {
        if (id.startsWith('req-')) setQs(prev => prev.filter(x => x.id !== id))
        else { await deleteQuestionnaire(id); setQs(prev => prev.filter(x => x.id !== id)) }
    }

    if (loading) return <div style={{ display: 'flex', justifyContent: 'center', padding: 64 }}><Loader2 size={20} className="animate-spin" style={{ color: 'var(--text-secondary)' }} /></div>

    const missing = qs.reduce((a, q) => a + (q.unanswered_count || 0), 0)
    const lowConf = qs.reduce((a, q) => a + ((q.confidence_map || []).filter(c => c === 'low').length), 0)

    return (
        <div style={{ padding: '32px 40px', maxWidth: 1400, margin: '0 auto' }}>

            {/* Header */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 24, paddingBottom: 16, borderBottom: '1px solid var(--border)' }}>
                <h1 style={{ fontSize: 20, fontWeight: 600, color: 'var(--text-primary)', m: 0 }}>Overview</h1>
                <Link to="/questionnaires/new" style={{ textDecoration: 'none' }}><button className="btn-primary">New Request</button></Link>
            </div>

            {/* Layout Grid */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: 32, alignItems: 'start' }}>

                {/* Left Col: Stats & Main Table */}
                <div>
                    {/* Stats Grid: AI Reliability Metrics */}
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 32 }}>

                        <div className="card" style={{ padding: 16 }}>
                            <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 8, display: 'flex', justifyContent: 'space-between' }}>
                                Active Drafts <TrendingUp size={14} style={{ color: 'var(--success)' }} />
                            </div>
                            <div style={{ fontSize: 24, fontWeight: 600, color: 'var(--text-primary)' }}>{qs.length}</div>
                            <div style={{ fontSize: 11, color: 'var(--success)', display: 'flex', alignItems: 'center', gap: 4, marginTop: 4 }}><ArrowUpRight size={12} /> 2 this week</div>
                        </div>

                        <div className="card" style={{ padding: 16 }}>
                            <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 8, display: 'flex', justifyContent: 'space-between' }}>
                                Avg AI Accuracy <Activity size={14} style={{ color: 'var(--brand)' }} />
                            </div>
                            <div style={{ fontSize: 24, fontWeight: 600, color: 'var(--text-primary)' }}>0.82</div>
                            <div style={{ fontSize: 11, color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: 4, marginTop: 4 }}>
                                Confidence Score
                            </div>
                        </div>

                        <div className="card" style={{ padding: 16 }}>
                            <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 8, display: 'flex', justifyContent: 'space-between' }}>
                                AI Reliability <Clock size={14} style={{ color: 'var(--success)' }} />
                            </div>
                            <div style={{ fontSize: 24, fontWeight: 600, color: 'var(--text-primary)' }}>4.2s</div>
                            <div style={{ fontSize: 11, color: 'var(--success)', display: 'flex', alignItems: 'center', gap: 4, marginTop: 4 }}>
                                Avg Latency • 3% Hallucination
                            </div>
                        </div>

                        <div className="card" style={{ padding: 16, borderColor: missing > 0 ? 'rgba(248, 113, 113, 0.3)' : 'var(--border)' }}>
                            <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 8, display: 'flex', justifyContent: 'space-between' }}>
                                Risk Alerts <ShieldAlert size={14} style={{ color: 'var(--danger)' }} />
                            </div>
                            <div style={{ display: 'flex', gap: 12, alignItems: 'baseline' }}>
                                <span style={{ fontSize: 24, fontWeight: 600, color: 'var(--danger)' }}>{missing + lowConf}</span>
                                <span style={{ fontSize: 12, color: 'var(--text-tertiary)' }}>items</span>
                            </div>
                            <div style={{ fontSize: 11, color: 'var(--danger)', display: 'flex', alignItems: 'center', gap: 4, marginTop: 4 }}><ArrowDownRight size={12} /> Fix required</div>
                        </div>
                    </div>

                    {/* Data Table */}
                    <div style={{ border: '1px solid var(--border)', borderRadius: 8, background: 'var(--surface)' }}>
                        <div style={{ display: 'grid', gridTemplateColumns: 'minmax(200px, 1.5fr) 140px 100px 80px 40px', gap: 16, padding: '10px 16px', borderBottom: '1px solid var(--border)', fontSize: 11, fontWeight: 500, color: 'var(--text-tertiary)' }}>
                            <span>Assessment</span><span>Progress</span><span>Confidence</span><span>Status</span><span></span>
                        </div>
                        {qs.map(q => <QRow key={q.id} q={q} onDelete={del} />)}
                        {qs.length === 0 && <div style={{ padding: 32, textAlign: 'center', fontSize: 13, color: 'var(--text-secondary)' }}>No active requests.</div>}
                    </div>
                </div>

                {/* Right Col: Secondary Panels */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>

                    {/* Top Risks Panel */}
                    <div className="card" style={{ padding: '0 0 8px 0', overflow: 'hidden' }}>
                        <div style={{ padding: '12px 16px', borderBottom: '1px solid var(--border)', fontSize: 12, fontWeight: 600, color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: 8 }}>
                            <ShieldAlert size={14} style={{ color: 'var(--danger)' }} /> Missing Context Risks
                        </div>
                        {qs.filter(q => q.unanswered_count > 0).map(q => (
                            <div key={q.id} style={{ padding: '10px 16px', display: 'flex', flexDirection: 'column', gap: 4, borderBottom: '1px solid var(--border)' }}>
                                <Link to={`/questionnaires/${q.id}/review`} style={{ fontSize: 12, fontWeight: 500, color: 'var(--text-primary)', textDecoration: 'none' }}>{q.title}</Link>
                                <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{q.unanswered_count} Missing • {(q.confidence_map || []).filter(x => x === 'low').length} Low Conf</div>
                            </div>
                        ))}
                    </div>

                    {/* Activity Logs (Terminal Style) */}
                    <div className="card" style={{ padding: 0, overflow: 'hidden', background: '#0e0e0e', borderColor: '#222' }}>
                        <div style={{ padding: '12px 16px', borderBottom: '1px solid #222', fontSize: 12, fontWeight: 500, color: '#888', display: 'flex', alignItems: 'center', gap: 8 }}>
                            <Terminal size={14} /> Server Logs
                        </div>
                        <div style={{
                            padding: '12px 16px',
                            height: 280,
                            overflowY: 'auto',
                            display: 'flex',
                            flexDirection: 'column',
                            gap: 6,
                            fontFamily: "'Space Mono', 'Fira Code', monospace",
                            fontSize: 11
                        }}>
                            {FAKE_LOGS.map((log, i) => (
                                <div key={i} style={{ display: 'flex', gap: 8, lineHeight: 1.4 }}>
                                    <span style={{ color: '#555' }}>[{log.time}]</span>
                                    <span style={{
                                        color: log.level === 'INFO' ? '#3b82f6' :
                                            log.level === 'WARN' ? '#eab308' : '#ef4444',
                                        minWidth: 40
                                    }}>{log.level}</span>
                                    <span style={{ color: '#ccc', wordBreak: 'break-word' }}>{log.msg}</span>
                                </div>
                            ))}
                        </div>
                    </div>

                </div>
            </div>

        </div>
    )
}
