// pages/NewQuestionnaire.jsx — Strict Flat-Design Form Input
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Plus, Loader2, X, AlertTriangle, ArrowRight, Lightbulb, Check } from 'lucide-react'

// Mimic Linear's structured split-pane for settings vs questions
export default function NewQuestionnaire() {
    const navigate = useNavigate()
    const [title, setTitle] = useState('')
    const [vendor, setVendor] = useState('')
    const [qs, setQs] = useState([{ num: 1, text: '', type: 'standard' }])
    const [loading, setLoad] = useState(false)
    const [error, setError] = useState('')

    const add = () => setQs([...qs, { num: qs.length + 1, text: '', type: 'standard' }])
    const remove = i => setQs(q => q.filter((_, idx) => idx !== i).map((item, idx) => ({ ...item, num: idx + 1 })))

    const update = (i, field, val) => setQs(q => q.map((item, idx) => idx === i ? { ...item, [field]: val } : item))

    const useExample = () => {
        setQs([
            { num: 1, text: 'Do you encrypt data at rest and in transit?', type: 'standard' },
            { num: 2, text: 'What authentication methods do you support?', type: 'standard' },
            { num: 3, text: 'Are you SOC 2 Type II compliant?', type: 'standard' }
        ])
        setTitle('Acme Corp Assessment')
        setVendor('Acme Corp')
    }

    const submit = (e) => {
        e.preventDefault()
        if (!qs.filter(q => q.text.trim()).length) return setError('Add at least one question.')
        setLoad(true)
        setTimeout(() => {
            navigate('/questionnaires/req-1/review') // mock redirect to fake review
        }, 1000)
    }

    return (
        <div style={{ padding: '32px 40px', maxWidth: 1000, margin: '0 auto' }}>

            {/* ── Page Header ── */}
            <div style={{ marginBottom: 32, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div>
                    <h1 style={{ fontSize: 20, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>New Security Request</h1>
                    <p style={{ fontSize: 13, color: 'var(--text-secondary)', margin: 0 }}>Create a new automated vendor assessment workflow.</p>
                </div>
                <button type="button" onClick={useExample} className="btn-secondary">
                    <Lightbulb size={14} /> Auto-fill Example
                </button>
            </div>

            {error && (
                <div style={{ background: 'var(--danger-bg)', border: '1px solid rgba(248,113,113,0.3)', borderRadius: 6, padding: '12px 16px', marginBottom: 24, display: 'flex', alignItems: 'center', gap: 12 }}>
                    <AlertTriangle size={16} style={{ color: 'var(--danger)' }} />
                    <span style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)' }}>{error}</span>
                </div>
            )}

            <form onSubmit={submit} style={{ display: 'grid', gridTemplateColumns: 'minmax(280px, 1fr) 2fr', gap: 32, alignItems: 'start' }}>

                {/* Left Column: Properties */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
                    <div>
                        <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 16 }}>Request Details</div>

                        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                            <div>
                                <label style={{ display: 'block', fontSize: 12, fontWeight: 500, color: 'var(--text-secondary)', marginBottom: 8 }}>Title</label>
                                <input required className="field" value={title} onChange={e => setTitle(e.target.value)} placeholder="e.g. Q3 Vendor Review" />
                            </div>
                            <div>
                                <label style={{ display: 'block', fontSize: 12, fontWeight: 500, color: 'var(--text-secondary)', marginBottom: 8 }}>Target Client / Vendor</label>
                                <input className="field" value={vendor} onChange={e => setVendor(e.target.value)} placeholder="Acme Corp" />
                            </div>
                        </div>
                    </div>
                </div>

                {/* Right Column: Questions Grid */}
                <div style={{ borderLeft: '1px solid var(--border)', paddingLeft: 32, minHeight: '60vh' }}>
                    <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 16 }}>Questionnaire Items</div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                        {qs.map((q, i) => (
                            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 12, background: 'var(--surface)', padding: 8, borderRadius: 6, border: '1px solid var(--border)' }}>

                                {/* Number Badge */}
                                <div style={{ width: 28, height: 28, borderRadius: 4, background: 'var(--background)', border: '1px solid var(--border)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 11, fontWeight: 600, color: 'var(--text-tertiary)', fontFamily: "'Space Mono', monospace" }}>
                                    {String(q.num).padStart(2, '0')}
                                </div>

                                {/* Question Input */}
                                <input required value={q.text} onChange={e => update(i, 'text', e.target.value)}
                                    placeholder="Type your security question..."
                                    style={{ flex: 1, background: 'transparent', border: 'none', color: 'var(--text-primary)', fontSize: 13, outline: 'none' }} />

                                {/* Remove */}
                                {qs.length > 1 && (
                                    <button type="button" onClick={() => remove(i)} className="btn-ghost" style={{ padding: 6, color: 'var(--text-tertiary)' }}><X size={14} /></button>
                                )}
                            </div>
                        ))}
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 24, paddingTop: 24, borderTop: '1px dashed var(--border)' }}>
                        <button type="button" onClick={add} className="btn-secondary"><Plus size={14} /> Add item</button>
                        <button type="submit" className="btn-primary" disabled={loading}>
                            {loading ? <Loader2 size={14} className="animate-spin" /> : <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}><Check size={14} /> Create Assessment</div>}
                        </button>
                    </div>
                </div>
            </form>
        </div>
    )
}
