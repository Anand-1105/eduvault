// pages/ReviewPage.jsx — Strict Flat-Design (Linear Style) Editor UI
import { useState, useEffect, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getQuestionnaire, generateAnswers, getCoverage } from '../api/questionnaires'
import { listAnswers, editAnswer, regenerateAnswer } from '../api/answers'
import { Sparkles, RefreshCw, Pencil, Check, X, ChevronDown, CheckCircle2, AlertTriangle, Download, Loader2, FileText, Search, BrainCircuit, History, Brain, User as UserIcon, Activity } from 'lucide-react'

// ── Realistic Fake Demo Data ──────────────────────────────────────
const FAKE_Q = { id: 'req-1', title: 'Acme Corp Security RFP 2026', vendor_name: 'Acme Corp', status: 'review' }
const FAKE_ANSWERS = [
    { id: 'ans-1', question_number: 1, question_text: "Do you encrypt data at rest, and if so, what standards do you follow?", is_answered: true, confidence_score: 0.95, answer_text: "Yes, Acme Corp encrypts all tenant data at rest using AES-256 encryption. Key management is handled through AWS KMS, with automated key rotation every 90 days. We comply with FIPS 140-2 standards.", human_edited: true, last_edited_by: 'Anand Singh', last_activity: '12m ago', has_history: true, previous_answer_text: "Yes, we use AES-256 encryption for data at rest.", evidence: [{ content: "All data at rest is encrypted using industry standard AES-256 via AWS KMS. Keys are rotated automatically on a 90-day cycle.", document_name: "Acme_Security_Architecture_v2.pdf", score: 0.98 }] },
    { id: 'ans-2', question_number: 2, question_text: "What is your process for managing and responding to security incidents within your platform?", is_answered: true, confidence_score: 0.38, answer_text: "We have an incident response policy. Our team responds to incidents.", human_edited: false, last_edited_by: 'AI Draft', last_activity: '15m ago', evidence: [{ content: "The incident response policy is outlined in Appendix B.", document_name: "Employee_Handbook.pdf", score: 0.45 }] },
    { id: 'ans-3', question_number: 3, question_text: "Please provide your FedRAMP High certification status and associated artifacts.", is_answered: false, confidence_score: 0, answer_text: "", human_edited: false, last_activity: '15m ago', evidence: [] }
]

function AIPipeline({ answered, unans, pct, isProcessing }) {
    const [currentStep, setCurrentStep] = useState(isProcessing ? 0 : 3)

    useEffect(() => {
        if (!isProcessing) { setCurrentStep(3); return }
        const timer = setInterval(() => {
            setCurrentStep(s => {
                if (s >= 3) { clearInterval(timer); return 3 }
                return s + 1
            })
        }, 800)
        return () => clearInterval(timer)
    }, [isProcessing])

    const steps = [
        { icon: FileText, label: 'Docs', active: currentStep >= 0, loading: currentStep === 0 && isProcessing },
        { icon: Search, label: 'Retrieval', active: currentStep >= 1, loading: currentStep === 1 && isProcessing },
        { icon: BrainCircuit, label: 'AI Engine', active: currentStep >= 2, loading: currentStep === 2 && isProcessing },
        { icon: CheckCircle2, label: 'Answers', active: currentStep >= 3, loading: false },
    ]

    return (
        <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 6, padding: '20px 24px', marginBottom: 24, display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 24 }}>
            <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'space-between', maxWidth: 460 }}>
                {steps.map((s, i) => (
                    <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <div style={{ width: 32, height: 32, borderRadius: 6, display: 'flex', alignItems: 'center', justifyContent: 'center', background: s.active ? 'var(--surface-hover)' : 'transparent', border: '1px solid var(--border)' }}>
                                {s.loading ? <Loader2 size={16} className="animate-spin" style={{ color: 'var(--text-primary)' }} /> : <s.icon size={16} style={{ color: s.active ? 'var(--text-primary)' : 'var(--text-tertiary)' }} />}
                            </div>
                            <span style={{ fontSize: 11, fontWeight: 500, color: s.active ? 'var(--text-primary)' : 'var(--text-tertiary)', letterSpacing: '0.02em', textTransform: 'uppercase' }}>{s.label}</span>
                        </div>
                        {i < steps.length - 1 && <div style={{ width: 40, height: 1, background: 'var(--border)' }}>
                            {s.loading && <div style={{ height: '100%', width: '50%', background: 'var(--text-primary)' }} />}
                        </div>}
                    </div>
                ))}
            </div>
            <div style={{ width: 1, height: 40, background: 'var(--border)' }} />
            <div style={{ display: 'flex', alignItems: 'center', gap: 24 }}>
                <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: 24, fontWeight: 600, color: 'var(--text-primary)', fontFamily: "'Space Mono', monospace" }}>{currentStep === 3 ? pct : '--'}<span style={{ fontSize: 14, color: 'var(--text-tertiary)' }}>%</span></div>
                    <div style={{ fontSize: 10, color: 'var(--text-tertiary)' }}>Coverage</div>
                </div>
            </div>
        </div>
    )
}

function ConfidenceBadge({ score }) {
    if (score == null) return null
    const pct = Math.round(score * 100)
    const isHigh = pct >= 80
    const isMid = pct >= 50 && pct < 80

    let label = 'Low Confidence'
    if (isHigh) label = 'High Confidence'
    else if (isMid) label = 'Moderate'

    return (
        <div className={`pill ${isHigh ? 'pill-success' : isMid ? 'pill-warning' : 'pill-danger'}`} style={{ fontFamily: "'Space Mono', monospace" }}>
            <div style={{ width: 4, height: 4, borderRadius: 2, background: 'currentColor' }} /> <span style={{ fontFamily: 'Inter, sans-serif' }}>{label}</span> ({pct}%)
        </div>
    )
}

function AnswerCard({ answer: init, onUpdate }) {
    const [answer, setAnswer] = useState(init)
    const [expanded, setExp] = useState(false)
    const [editing, setEdit] = useState(false)
    const [editText, setEText] = useState('')
    const [saving, setSaving] = useState(false)
    const [showEv, setShowEv] = useState(false)
    const [showDiff, setShowDiff] = useState(false)

    const a = answer
    const isLowConf = a.is_answered && a.confidence_score < 0.40

    const saveEdit = async () => {
        setSaving(true)
        setTimeout(() => {
            setAnswer({ ...a, answer_text: editText, human_edited: true, has_history: true, previous_answer_text: a.answer_text, last_edited_by: 'You', last_activity: 'Just now' })
            setEdit(false); setSaving(false)
        }, 400)
    }

    return (
        <div style={{
            background: 'var(--surface)', border: '1px solid var(--border)',
            borderLeft: expanded ? '2px solid var(--text-primary)' : '2px solid transparent',
            borderRadius: 6, marginBottom: 16, overflow: 'hidden',
            transition: 'border-color 0.1s'
        }}>

            {/* ── Header ── */}
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: 16, padding: '16px 20px', cursor: 'pointer', background: expanded ? 'var(--surface-hover)' : 'transparent' }} onClick={() => !editing && setExp(x => !x)}>
                <div style={{ fontSize: 12, fontWeight: 500, color: 'var(--text-tertiary)', fontFamily: "'Space Mono', monospace", marginTop: 2 }}>{String(a.question_number).padStart(2, '0')}</div>
                <div style={{ flex: 1 }}>
                    <p style={{ fontSize: 14, fontWeight: 500, color: 'var(--text-primary)', lineHeight: 1.5, margin: 0 }}>{a.question_text}</p>
                    {!expanded && (
                        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginTop: 8 }}>
                            <span style={{ fontSize: 11, color: 'var(--text-tertiary)', display: 'flex', alignItems: 'center', gap: 4 }}>
                                {a.human_edited ? <UserIcon size={12} /> : <Brain size={12} />} {a.last_edited_by || 'AI'} • {a.last_activity}
                            </span>
                            {isLowConf && <span style={{ color: 'var(--danger)', fontSize: 11, display: 'flex', alignItems: 'center', gap: 4 }}><AlertTriangle size={12} /> Risk</span>}
                        </div>
                    )}
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                    {a.is_answered && <ConfidenceBadge score={a.confidence_score} />}
                    <ChevronDown size={16} style={{ color: 'var(--text-secondary)', transform: expanded ? 'rotate(180deg)' : 'none' }} />
                </div>
            </div>

            {/* ── Editor Body ── */}
            {expanded && (
                <div style={{ padding: '0 20px 20px 48px' }}>
                    {!a.is_answered ? (
                        <div style={{ background: 'var(--danger-bg)', border: '1px solid rgba(248,113,113,0.3)', borderRadius: 6, padding: '16px', display: 'flex', gap: 12 }}>
                            <AlertTriangle size={16} style={{ color: 'var(--danger)' }} />
                            <div>
                                <p style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)', margin: '0 0 6px' }}>Manual Input Required</p>
                                <p style={{ fontSize: 13, color: 'var(--danger)', margin: '0 0 12px' }}>No relevant snippets found in context docs.</p>
                                <button className="btn-secondary" onClick={() => { setEText(''); setEdit(true) }}><Pencil size={12} /> Draft Answer</button>
                            </div>
                        </div>
                    ) : editing ? (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                            <textarea value={editText} onChange={e => setEText(e.target.value)} autoFocus
                                style={{
                                    width: '100%', minHeight: 140, background: 'var(--background)',
                                    border: '1px solid var(--border)', borderRadius: 6, padding: '16px',
                                    fontSize: 14, color: 'var(--text-primary)', lineHeight: 1.6, fontFamily: 'inherit', resize: 'vertical',
                                    outline: 'none'
                                }} onFocus={e => e.target.style.borderColor = 'var(--text-secondary)'} onBlur={e => e.target.style.borderColor = 'var(--border)'} />
                            <div style={{ display: 'flex', gap: 8 }}>
                                <button className="btn-primary" onClick={saveEdit} disabled={saving}>{saving ? <Loader2 size={14} className="animate-spin" /> : 'Save changes'}</button>
                                <button className="btn-secondary" onClick={() => setEdit(false)}>Cancel</button>
                            </div>
                        </div>
                    ) : (
                        <>
                            {showDiff && a.has_history ? (
                                <div style={{ padding: '16px', background: 'var(--background)', border: '1px solid var(--border)', borderRadius: 6, marginBottom: 16 }}>
                                    <p style={{ fontSize: 11, color: 'var(--text-secondary)', fontWeight: 500, textTransform: 'uppercase', marginBottom: 8 }}>Diff View</p>
                                    <p style={{ fontSize: 13, color: 'var(--danger)', textDecoration: 'line-through', marginBottom: 8 }}>{a.previous_answer_text}</p>
                                    <p style={{ fontSize: 13, color: 'var(--success)' }}>{a.answer_text}</p>
                                </div>
                            ) : (
                                <>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12, fontSize: 11, color: 'var(--text-tertiary)' }}>
                                        {a.human_edited ? <UserIcon size={12} /> : <Brain size={12} />} {a.last_edited_by} • {a.last_activity}
                                    </div>
                                    <p style={{ fontSize: 14, color: 'var(--text-primary)', lineHeight: 1.6, margin: '0 0 24px', whiteSpace: 'pre-wrap' }}>{a.answer_text}</p>
                                </>
                            )}

                            {/* Toolbar */}
                            <div style={{ display: 'flex', alignItems: 'center', gap: 12, borderTop: '1px solid var(--border)', paddingTop: 16 }}>
                                <button className="btn-ghost" onClick={() => { setEText(a.answer_text || ''); setEdit(true) }}><Pencil size={12} /> Edit</button>
                                <button className="btn-ghost" onClick={() => setShowEv(!showEv)} style={{ color: showEv ? 'var(--text-primary)' : 'var(--text-secondary)' }}><Search size={12} /> Sources</button>
                                {a.has_history && <button className="btn-ghost" onClick={() => setShowDiff(!showDiff)}><History size={12} /> History</button>}
                            </div>

                            {/* Transparent Evidence Panel */}
                            {showEv && a.evidence?.length > 0 && (
                                <div style={{ marginTop: 16, padding: '16px', background: 'var(--background)', border: '1px solid var(--border)', borderRadius: 6 }}>
                                    <p style={{ fontSize: 11, fontWeight: 500, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.04em', marginBottom: 12 }}>Retrieved Snippets</p>
                                    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                                        {a.evidence.map((ev, i) => (
                                            <div key={i} style={{ padding: '12px', background: 'var(--surface)', borderLeft: '2px solid var(--text-tertiary)', fontSize: 12 }}>
                                                <p style={{ color: 'var(--text-primary)', margin: '0 0 8px', fontStyle: 'italic' }}>"{ev.content}"</p>
                                                <span style={{ color: 'var(--text-tertiary)', fontFamily: "'Space Mono', monospace", fontSize: 10 }}>{ev.document_name}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </>
                    )}
                </div>
            )}
        </div>
    )
}

export default function ReviewPage() {
    const { id } = useParams()
    const navigate = useNavigate()
    const [q, setQ] = useState(null)
    const [answers, setAnswers] = useState([])
    const [loading, setLoad] = useState(true)
    const [generating, setGen] = useState(true)

    useEffect(() => {
        setTimeout(() => { setQ(FAKE_Q); setAnswers(FAKE_ANSWERS); setLoad(false) }, 400)
        setTimeout(() => { setGen(false) }, 2400)
    }, [id])

    if (loading) return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}><Loader2 size={24} className="animate-spin" style={{ color: 'var(--text-secondary)' }} /></div>

    const answered = answers.filter(a => a.is_answered).length
    const unanswered = answers.length - answered
    const pct = answers.length ? Math.round(answered / answers.length * 100) : 0
    const lowConf = answers.filter(a => a.is_answered && a.confidence_score < 0.50).length

    return (
        <div style={{ padding: '32px 40px', maxWidth: 1000, margin: '0 auto' }}>

            {/* ── Salesperson Mode Warning (Flat Yellow) ── */}
            {(unanswered > 0 || lowConf > 0) && (
                <div style={{ background: 'var(--warning-bg)', border: '1px solid var(--warning)', borderRadius: 6, padding: '12px 16px', marginBottom: 24, display: 'flex', alignItems: 'center', gap: 12 }}>
                    <AlertTriangle size={16} style={{ color: 'var(--warning)' }} />
                    <div>
                        <p style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)', margin: 0 }}>Review required</p>
                        <p style={{ fontSize: 12, color: 'var(--warning)', margin: 0 }}>{unanswered} missing, {lowConf} low confidence. Fix before export.</p>
                    </div>
                </div>
            )}

            {/* ── Header ── */}
            <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: 32 }}>
                <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8, fontSize: 12, color: 'var(--text-tertiary)', fontWeight: 500 }}>
                        <span style={{ cursor: 'pointer' }} onClick={() => navigate('/')}>Dashboard</span>
                        <span>/</span>
                        <span style={{ color: 'var(--text-primary)' }}>{q?.vendor_name}</span>
                    </div>
                    <h1 style={{ fontSize: 24, fontWeight: 600, color: 'var(--text-primary)', margin: 0 }}>{q?.title}</h1>
                </div>
                <button className="btn-secondary" disabled={unanswered > 0}><Download size={14} /> Export</button>
            </div>

            <AIPipeline answered={answered} unans={unanswered} pct={pct} isProcessing={generating} />

            {/* ── Editor List ── */}
            <div style={{ marginTop: 24 }}>
                {answers.map(a => <AnswerCard key={a.id} answer={a} />)}
            </div>
        </div>
    )
}
